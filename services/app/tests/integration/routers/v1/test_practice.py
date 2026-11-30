import asyncio
import json

import httpx
import pytest
from pydantic import SecretStr
from sqlalchemy import select

from app.models import PracticeQuiz

pytestmark = pytest.mark.anyio


@pytest.fixture
async def practice_quiz(client, student_headers, learned_course):
    course, _, _ = learned_course
    response = await client.post(
        "/api/v1/me/practice-quizzes",
        headers=student_headers,
        json={"course_id": course["id"], "question_count": 5},
    )
    assert response.status_code == 201, response.text
    return response.json()


def ai_response(lesson_id):
    return {
        "status": "completed",
        "output": [
            {
                "type": "message",
                "content": [
                    {
                        "type": "output_text",
                        "text": json.dumps(
                            {
                                "questions": [
                                    {
                                        "source_lesson_id": lesson_id,
                                        "prompt": "Which collection is immutable?",
                                        "options": ["list", "tuple"],
                                        "correct_option": 1,
                                    }
                                ]
                            }
                        ),
                    }
                ],
            }
        ],
    }


async def test_ai_generation_uses_only_completed_material(
    client, application, student_headers, learned_course, respx_mock
):
    course, lessons, _ = learned_course
    application.state.settings.quiz_generator = "openai"
    application.state.settings.openai_api_key = SecretStr("test-api-key")
    application.state.settings.openai_model = "configured-model"
    route = respx_mock.post("https://api.openai.com/v1/responses").mock(
        return_value=httpx.Response(200, json=ai_response(lessons[0]["id"]))
    )
    response = await client.post(
        "/api/v1/me/practice-quizzes",
        headers=student_headers,
        json={"course_id": course["id"], "question_count": 1},
    )
    assert response.status_code == 201, response.text
    assert response.json()["source"] == "openai"
    assert "correct_option" not in response.text
    sent = json.loads(route.calls[0].request.content)
    assert sent["store"] is False
    assert sent["text"]["format"]["strict"] is True
    material = json.loads(sent["input"][1]["content"])
    assert [item["lesson_id"] for item in material["lessons"]] == [lessons[0]["id"]]
    assert "password" not in str(material) and "username" not in str(material)
    result = await client.post(
        f"/api/v1/me/practice-quizzes/{response.json()['id']}/submit",
        headers=student_headers,
        json={"answers": [{"question_id": 1, "option": 1}]},
    )
    assert result.json()["score"] == 100


@pytest.mark.parametrize(
    "failure",
    ["http", "timeout", "refusal", "invalid_json", "unlearned", "invalid_option", "wrong_count"],
)
async def test_ai_failures_never_persist_bad_quizzes(
    client, application, student_headers, learned_course, respx_mock, failure
):
    course, lessons, _ = learned_course
    application.state.settings.quiz_generator = "openai"
    application.state.settings.openai_api_key = SecretStr("test-api-key")
    application.state.settings.openai_model = "configured-model"
    body = ai_response(lessons[0]["id"])
    if failure == "refusal":
        body["output"] = [{"type": "message", "content": [{"type": "refusal", "refusal": "No"}]}]
    elif failure == "invalid_json":
        body["output"][0]["content"][0]["text"] = "invalid"
    elif failure in ("unlearned", "invalid_option", "wrong_count"):
        content = json.loads(body["output"][0]["content"][0]["text"])
        if failure == "unlearned":
            content["questions"][0]["source_lesson_id"] = lessons[1]["id"]
        elif failure == "invalid_option":
            content["questions"][0]["correct_option"] = 5
        else:
            content["questions"] *= 2
        body["output"][0]["content"][0]["text"] = json.dumps(content)
    route = respx_mock.post("https://api.openai.com/v1/responses")
    if failure == "timeout":
        route.mock(side_effect=httpx.ReadTimeout("Timed out"))
    else:
        route.mock(return_value=httpx.Response(429 if failure == "http" else 200, json=body))
    response = await client.post(
        "/api/v1/me/practice-quizzes",
        headers=student_headers,
        json={"course_id": course["id"], "question_count": 1},
    )
    assert response.status_code == 502
    async with application.state.sessions() as db:
        assert await db.scalar(select(PracticeQuiz.id)) is None


async def test_ai_configuration_is_required(client, application, student_headers, learned_course):
    course, _, _ = learned_course
    application.state.settings.quiz_generator = "openai"
    application.state.settings.openai_api_key = None
    response = await client.post(
        "/api/v1/me/practice-quizzes", headers=student_headers, json={"course_id": course["id"]}
    )
    assert response.status_code == 503


async def test_waiting_for_ai_does_not_block_other_requests(
    client, application, student_headers, learned_course, respx_mock
):
    course, _, _ = learned_course
    application.state.settings.quiz_generator = "openai"
    application.state.settings.openai_api_key = SecretStr("test-api-key")
    application.state.settings.openai_model = "configured-model"
    started = asyncio.Event()
    release = asyncio.Event()

    async def provider_response(request):
        started.set()
        await release.wait()
        return httpx.Response(503)

    respx_mock.post("https://api.openai.com/v1/responses").mock(side_effect=provider_response)
    generation = asyncio.create_task(
        client.post(
            "/api/v1/me/practice-quizzes", headers=student_headers, json={"course_id": course["id"]}
        )
    )
    try:
        await asyncio.wait_for(started.wait(), timeout=3)
        assert not generation.done()
        response = await asyncio.wait_for(client.get("/api/v1/health/live"), timeout=1)
        assert response.status_code == 200
    finally:
        release.set()
        response = await generation
    assert response.status_code == 502


async def test_uses_only_completed_questions(client, student_headers, learned_course):
    course, lessons, _ = learned_course
    response = await client.post(
        "/api/v1/me/practice-quizzes",
        headers=student_headers,
        json={"course_id": course["id"], "question_count": 5},
    )
    assert response.status_code == 201
    quiz = response.json()
    assert quiz["source"] == "local" and len(quiz["questions"]) == 1
    assert quiz["questions"][0]["source_lesson_id"] == lessons[0]["id"]
    assert "correct_option" not in response.text


@pytest.mark.parametrize("value", [0, -1, 2147483648, 9223372036854775808, 10**100])
async def test_identifier_bounds(client, student_headers, value):
    assert (
        await client.post(
            "/api/v1/me/practice-quizzes", headers=student_headers, json={"course_id": value}
        )
    ).status_code == 422


async def test_practice_requires_learned_material(client, student_headers, course_factory):
    course, lessons, _ = await course_factory(with_test=False)
    payload = {"course_id": course["id"]}
    assert (
        await client.post("/api/v1/me/practice-quizzes", headers=student_headers, json=payload)
    ).status_code == 403
    await client.post(f"/api/v1/courses/{course['id']}/enroll", headers=student_headers)
    assert (
        await client.post("/api/v1/me/practice-quizzes", headers=student_headers, json=payload)
    ).status_code == 409
    await client.post(f"/api/v1/lessons/{lessons[0]['id']}/complete", headers=student_headers)
    assert (
        await client.post("/api/v1/me/practice-quizzes", headers=student_headers, json=payload)
    ).status_code == 409


async def test_read_is_private(client, student_headers, practice_quiz, account_factory):
    url = f"/api/v1/me/practice-quizzes/{practice_quiz['id']}"
    assert (await client.get(url, headers=student_headers)).json() == practice_quiz
    _, other, _ = await account_factory("other")
    assert (await client.get(url, headers=other)).status_code == 404


async def test_list_is_private(client, student_headers, practice_quiz, account_factory):
    assert (await client.get("/api/v1/me/practice-quizzes", headers=student_headers)).json()[
        "items"
    ] == [practice_quiz]
    _, other, _ = await account_factory("other")
    assert (await client.get("/api/v1/me/practice-quizzes", headers=other)).json()["total"] == 0


async def test_grading_is_private_single_use_and_does_not_change_progress(
    client, student_headers, practice_quiz, account_factory
):
    url = f"/api/v1/me/practice-quizzes/{practice_quiz['id']}/submit"
    payload = {"answers": [{"question_id": 1, "option": 0}]}
    _, other, _ = await account_factory("other")
    assert (await client.post(url, headers=other, json=payload)).status_code == 404
    response = await client.post(url, headers=student_headers, json=payload)
    assert response.status_code == 200 and response.json()["score"] == 100
    assert response.json()["submitted_at"] is not None
    assert "correct_option" not in response.text
    assert (await client.post(url, headers=student_headers, json=payload)).status_code == 409
    assert (
        await client.get(
            f"/api/v1/me/courses/{practice_quiz['course_id']}/progress", headers=student_headers
        )
    ).json()["progress_percent"] == 50
