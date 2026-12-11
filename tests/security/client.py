"""HTTP-only helpers shared by external checks and ZAP fixture preparation."""

import json
import os
import ssl
from pathlib import Path

import httpx


def open_client():
    return httpx.Client(
        base_url=os.environ["SECURITY_BASE_URL"],
        verify=ssl.create_default_context(cafile=os.environ["SECURITY_CA"]),
        timeout=20,
    )


def read_accounts():
    return json.loads(Path(os.environ["SECURITY_ACCOUNTS"]).read_text())


def login(client, account):
    response = client.post("/api/v1/auth/login", json=account)
    response.raise_for_status()
    return response.json()


def bearer(tokens):
    return {"Authorization": f"Bearer {tokens['access_token']}"}


def seed_course(client, admin_headers):
    def post(path, body):
        response = client.post(path, json=body, headers=admin_headers)
        response.raise_for_status()
        return response.json()

    course = post(
        "/api/v1/admin/courses", {"title": "Security training", "description": "Disposable fixture"}
    )
    lesson = post(
        f"/api/v1/admin/courses/{course['id']}/lessons",
        {"title": "TLS", "content": "TLS protects data in transit.", "position": 1},
    )
    question = post(
        f"/api/v1/admin/lessons/{lesson['id']}/questions",
        {
            "prompt": "What protects data in transit?",
            "options": ["TLS", "Plain HTTP"],
            "correct_option": 0,
            "position": 1,
        },
    )
    response = client.put(
        f"/api/v1/admin/courses/{course['id']}",
        json={"title": course["title"], "published": True},
        headers=admin_headers,
    )
    response.raise_for_status()
    return {"course_id": course["id"], "lesson_id": lesson["id"], "question_id": question["id"]}
