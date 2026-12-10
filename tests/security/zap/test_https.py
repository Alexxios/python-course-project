"""Seed disposable data, verify the HTTPS edge, and export authenticated scan specs."""

import asyncio
import copy
import json
import os
import secrets
import socket
import ssl
from pathlib import Path

import httpx
import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import Settings
from app.database import create_database
from app.models import User
from app.security import PASSWORD_HASH

OUTPUT = Path("/zap/wrk")
BASE = "https://nginx"
pytestmark = pytest.mark.skipif(
    os.environ.get("DAST_RUN") != "1",
    reason="Run with just security-zap against the disposable Compose stack",
)


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def check_tls():
    result = {}
    for version in (ssl.TLSVersion.TLSv1_2, ssl.TLSVersion.TLSv1_3):
        context = ssl.create_default_context(cafile="/security-ca.pem")
        context.minimum_version = context.maximum_version = version
        with (
            socket.create_connection(("nginx", 443), timeout=5) as connection,
            context.wrap_socket(connection, server_hostname="nginx") as secured,
        ):
            result[version.name] = secured.version()
    for version in (ssl.TLSVersion.TLSv1, ssl.TLSVersion.TLSv1_1):
        context = ssl.create_default_context(cafile="/security-ca.pem")
        context.minimum_version = context.maximum_version = version
        context.set_ciphers("ALL:@SECLEVEL=0")
        try:
            with (
                socket.create_connection(("nginx", 443), timeout=5) as connection,
                context.wrap_socket(connection, server_hostname="nginx"),
            ):
                raise RuntimeError(f"Legacy protocol accepted: {version.name}")
        except ssl.SSLError:
            result[version.name] = "rejected"
    return result


async def prepare():
    tls = ssl.create_default_context(cafile="/security-ca.pem")
    engine = create_database(Settings().database_url)
    passwords = {role: secrets.token_urlsafe(32) for role in ("student", "admin", "readonly")}
    try:
        async with AsyncSession(engine) as db, db.begin():
            for role, password in passwords.items():
                db.add(
                    User(
                        username=f"zap_{role}",
                        first_name="ZAP",
                        last_name=role,
                        role=role,
                        password_hash=PASSWORD_HASH.hash(password),
                    )
                )
    finally:
        await engine.dispose()

    async with httpx.AsyncClient(base_url=BASE, verify=tls, timeout=20) as client:
        for _attempt in range(60):
            try:
                response = await client.get("/api/v1/me")
                # nginx can start before Docker DNS publishes the healthy API.
                if response.status_code not in (502, 503):
                    break
            except httpx.ConnectError:
                pass
            await asyncio.sleep(1)
        else:
            raise RuntimeError("nginx did not become available")
        require(response.status_code == 401, "Anonymous access was not rejected")
        canonical = await client.get(
            "/api/v1/me/",
            headers={"X-Forwarded-Proto": "http", "X-Forwarded-For": "203.0.113.1"},
        )
        require(
            canonical.status_code == 307
            and canonical.headers["location"] == "https://nginx/api/v1/me",
            "API must trust nginx's HTTPS scheme and ignore spoofed forwarding headers",
        )
        for header in (
            "strict-transport-security",
            "content-security-policy",
            "x-content-type-options",
            "x-frame-options",
            "referrer-policy",
            "permissions-policy",
            "cache-control",
        ):
            require(header in response.headers, f"Missing security header: {header}")
        require(
            "server" not in response.headers or "/" not in response.headers["server"],
            "Server version exposed",
        )
        require(
            (await client.get("/api/v1/health/ready")).status_code == 404, "Internal probe exposed"
        )
        for path in (
            "/api/v1/openapi.json",
            "/api/v1/docs",
            "/api/v1/docs/oauth2-redirect",
            "/api/v1/redoc",
        ):
            require((await client.get(path)).status_code == 404, f"Documentation exposed: {path}")
        redirect = await client.get("http://nginx/api/v1/me", headers={"Host": "untrusted.example"})
        require(
            redirect.status_code == 308
            and redirect.headers["location"] == "https://nginx:443/api/v1/me",
            "Unsafe HTTPS redirect",
        )
        oversized = await client.post("/api/v1/auth/login", content=b"x" * (1024 * 1024 + 1))
        require(
            oversized.headers.get("content-type", "").startswith("application/json"),
            "Edge errors must be JSON",
        )
        require(
            oversized.status_code == 413
            and oversized.headers.get("x-content-type-options") == "nosniff",
            "Request body limit failed",
        )
        tokens = {}
        for role, password in passwords.items():
            login = await client.post(
                "/api/v1/auth/login", json={"username": f"zap_{role}", "password": password}
            )
            require(login.status_code == 200, f"Cannot authenticate {role}")
            tokens[role] = login.json()["access_token"]
        headers = {role: {"Authorization": f"Bearer {token}"} for role, token in tokens.items()}

        async def post(path, body, role="admin", status=201):
            response = await client.post(path, json=body, headers=headers[role])
            require(response.status_code == status, f"Seed request {path}: {response.status_code}")
            return response.json()

        course = await post(
            "/api/v1/admin/courses",
            {"title": "Security training", "description": "Disposable scan data"},
        )
        lesson = await post(
            f"/api/v1/admin/courses/{course['id']}/lessons",
            {"title": "TLS", "content": "TLS protects data in transit.", "position": 1},
        )
        question = await post(
            f"/api/v1/admin/lessons/{lesson['id']}/questions",
            {
                "prompt": "What protects data in transit?",
                "options": ["TLS", "Plain HTTP"],
                "correct_option": 0,
                "position": 1,
            },
        )
        published = await client.put(
            f"/api/v1/admin/courses/{course['id']}",
            json={"title": course["title"], "published": True},
            headers=headers["admin"],
        )
        require(published.status_code == 200, "Cannot publish seeded course")
        quiz_ids = {}
        for role in ("student", "admin"):
            await post(f"/api/v1/courses/{course['id']}/enroll", None, role)
            await post(
                f"/api/v1/lessons/{lesson['id']}/attempts",
                {"answers": [{"question_id": question["id"], "option": 0}]},
                role,
            )
            quiz = await post(
                "/api/v1/me/practice-quizzes",
                {"course_id": course["id"], "question_count": 1},
                role,
            )
            quiz_ids[role] = quiz["id"]
        require(
            (await client.get("/api/v1/courses", headers=headers["readonly"])).status_code == 200,
            "Reader cannot read",
        )
        require(
            (
                await client.post(
                    f"/api/v1/courses/{course['id']}/enroll", headers=headers["readonly"]
                )
            ).status_code
            == 403,
            "Reader can write",
        )
        require(
            (await client.get("/api/v1/admin/courses", headers=headers["student"])).status_code
            == 403,
            "Student can administer",
        )

    # Read the schema from the running target. No second application is constructed.
    async with httpx.AsyncClient(base_url="http://api", timeout=20) as internal:
        response = await internal.get("/api/v1/openapi.json")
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
            "Submission": {"answers": [{"question_id": 1, "option": 0}]},
            "PracticeRequest": {"course_id": 1, "question_count": 1},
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
                        parameter["example"] = (
                            quiz_ids.get(role, 1) if parameter["name"] == "quiz_id" else 1
                        )
        (OUTPUT / f"{role}-openapi.json").write_text(json.dumps(spec))
    # Container UID 1000 (ZAP) must read this disposable credential file. Cleanup removes it.
    token_file = OUTPUT / "tokens.json"
    token_file.write_text(json.dumps(tokens))
    token_file.chmod(0o644)
    (OUTPUT / "edge-checks.json").write_text(
        json.dumps(
            {
                "tls": check_tls(),
                "https_redirect": "passed",
                "headers": "passed",
                "body_limit": "passed",
                "authorization": "passed",
            },
            indent=2,
        )
    )
    print(
        "HTTPS, legacy TLS rejection, headers, body limit and authorization checks passed; scan fixtures ready."
    )


def test_https_and_prepare_scan():
    asyncio.run(prepare())
