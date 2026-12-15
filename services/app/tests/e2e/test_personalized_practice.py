from .learning import add_question, answer_lesson, enroll, progress, publish, submission


def test_practice_uses_only_completed_material_and_preserves_progress(
    admin, draft, register_student, login
):
    course, first, second = draft
    add_question(admin, second, "Which collection is immutable?", ["tuple", "list"])
    publish(admin, course)
    student = login(register_student())
    enroll(student, course)
    answer_lesson(student, first, "list")
    assert progress(student, course)["progress_percent"] == 50

    path = "me/practice-quizzes"
    quiz = student("POST", path, status=201, json={"course_id": course["id"], "question_count": 2})
    assert quiz["source"] == "local"
    (question,) = quiz["questions"]
    assert question["source_lesson_id"] == first["id"]
    assert question["prompt"] == "Which collection is mutable?"
    answers = submission(question, "list")
    submit_path = f"{path}/{quiz['id']}/submit"
    assert student("POST", submit_path, json=answers)["score"] == 100
    (saved,) = student("GET", path)["items"]
    assert saved["id"] == quiz["id"]
    assert saved["score"] == 100
    assert progress(student, course)["progress_percent"] == 50
    student("POST", submit_path, status=409, json=answers)
