"""Prepare ZAP fixtures via HTTP after the stand is ready; this is not a test."""

import copy
import json
import os
from pathlib import Path

import httpx
from client import bearer, login, open_client, read_accounts, seed_course

OUTPUT = Path("/zap/wrk")
BASE = os.environ["SECURITY_BASE_URL"]


def main():
    with open_client() as client:
        sessions = {role: login(client, account) for role, account in read_accounts().items()}
        headers = {role: bearer(session) for role, session in sessions.items()}
        ids = seed_course(client, headers["admin"])
        role_ids = {}
        for role in ("student", "admin"):
            response = client.post(
                f"/api/v1/courses/{ids['course_id']}/enroll", headers=headers[role]
            )
            response.raise_for_status()
            response = client.post(
                f"/api/v1/lessons/{ids['lesson_id']}/attempts",
                json={"answers": [{"question_id": ids["question_id"], "option": 0}]},
                headers=headers[role],
            )
            response.raise_for_status()
            attempt = response.json()
            response = client.post(
                "/api/v1/me/practice-quizzes",
                json={"course_id": ids["course_id"], "question_count": 1},
                headers=headers[role],
            )
            response.raise_for_status()
            role_ids[role] = {"quiz_id": response.json()["id"], "attempt_id": attempt["id"]}
    # The schema belongs to the actual running API and stays behind nginx.
    response = httpx.get("http://api/api/v1/openapi.json", timeout=20)
    response.raise_for_status()
    schema = response.json()
    for role in ("anonymous", "student", "admin"):
        spec = copy.deepcopy(schema)
        spec["servers"] = [{"url": BASE}]
        spec["paths"] = {
            path: operations
            for path, operations in spec["paths"].items()
            if (
                path in {"/api/v1/auth/register", "/api/v1/auth/login", "/api/v1/auth/refresh"}
                if role == "anonymous"
                else not path.startswith(("/api/v1/auth/", "/api/v1/health/"))
                and (role == "admin" or not path.startswith("/api/v1/admin/"))
            )
        }
        examples = {
            "Register": {
                "username": "zap_new",
                "first_name": "Scan",
                "last_name": "User",
                "password": "a valid disposable scan password",
            },
            "Login": {"username": "zap_missing", "password": "a valid disposable scan password"},
            "Refresh": {"refresh_token": "invalid-disposable-refresh-token"},
            "CourseCreate": {
                "title": "ZAP course",
                "description": "Scan fixture",
                "passing_score": 70,
            },
            "CourseUpdate": {
                "title": "ZAP course",
                "description": "Scan fixture",
                "passing_score": 70,
                "published": False,
            },
            "LessonWrite": {"title": "ZAP lesson", "content": "Scan fixture", "position": 10},
            "QuestionWrite": {
                "prompt": "Which protects transport?",
                "options": ["TLS", "HTTP"],
                "correct_option": 0,
                "position": 10,
            },
            "Submission": {"answers": [{"question_id": ids["question_id"], "option": 0}]},
            "PracticeRequest": {"course_id": ids["course_id"], "question_count": 1},
        }
        for name, example in examples.items():
            if name in spec["components"]["schemas"]:
                spec["components"]["schemas"][name]["example"] = example
        for operations in spec["paths"].values():
            for operation in operations.values():
                body = operation.get("requestBody", {}).get("content", {}).get("application/json")
                if body:
                    name = body.get("schema", {}).get("$ref", "").split("/")[-1]
                    if name in examples:
                        body["example"] = examples[name]
                for parameter in operation.get("parameters", []):
                    if parameter["in"] == "path":
                        parameter["example"] = role_ids.get(role, {}).get(
                            parameter["name"], ids.get(parameter["name"], 1)
                        )
        (OUTPUT / f"{role}-openapi.json").write_text(json.dumps(spec))
    # The ZAP container reads only short-lived tokens for this disposable target.
    tokens = {role: session["access_token"] for role, session in sessions.items()}
    token_file = OUTPUT / "tokens.json"
    token_file.write_text(json.dumps(tokens))
    token_file.chmod(0o644)
    print("ZAP HTTP fixtures and live OpenAPI specifications are ready.")


if __name__ == "__main__":
    main()
