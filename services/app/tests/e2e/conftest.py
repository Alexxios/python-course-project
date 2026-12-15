"""Run the deployed API once per session on an isolated Compose network and database."""

import os
import secrets
import subprocess
from functools import partial
from pathlib import Path
from uuid import uuid4

import httpx
import pytest

from .learning import add_question, publish

ROOT = Path(__file__).resolve().parents[4]


@pytest.fixture(scope="session")
def admin_credentials():
    return {"username": "e2e_admin", "password": secrets.token_urlsafe(24)}


@pytest.fixture(scope="session")
def api_url(admin_credentials):
    project = f"learning-e2e-{uuid4().hex}"
    image = f"{project}:local"
    compose = [
        "docker",
        "compose",
        "-p",
        project,
        "--env-file",
        ".env.example",
        "-f",
        "infra/docker-compose.yml",
        "-f",
        "infra/docker-compose.dev.yml",
    ]

    compose_env = {
        **os.environ,
        "APP_IMAGE": image,
        "APP_PORT": "0",
        "POSTGRES_PORT": "0",
        "REDIS_PORT": "0",
        "DOCS_ENABLED": "true",
        "RATE_LIMIT_AUTH": "60/minute",
        "QUIZ_GENERATOR": "local",
        "OPENAI_API_KEY": "",
    }

    def run(*args, env=compose_env, **kwargs):
        return subprocess.run(
            [*compose, *args],
            cwd=ROOT,
            check=True,
            text=True,
            env=env,
            **kwargs,
        )

    # Both migrate and api run the same image built from this checkout.
    run("build", "api")
    try:
        run("up", "--no-build", "--wait", "--wait-timeout", "180", "api")
        run(
            "exec",
            "-T",
            "-e",
            "LEARNING_ADMIN_PASSWORD",
            "api",
            "uv",
            "run",
            "--no-sync",
            "python",
            "-m",
            "app",
            "create-admin",
            "--username",
            admin_credentials["username"],
            "--first-name",
            "Course",
            "--last-name",
            "Author",
            env={**compose_env, "LEARNING_ADMIN_PASSWORD": admin_credentials["password"]},
        )
        address = run("port", "api", "80", capture_output=True).stdout.strip()
        yield f"http://{address}/api/v1/"
    finally:
        run("down", "--volumes")
        subprocess.run(["docker", "image", "rm", image], check=True)


@pytest.fixture(scope="session")
def api(api_url):
    with httpx.Client(base_url=api_url, timeout=15, trust_env=False) as client:

        def request(method, path, *, status=200, **kwargs):
            response = client.request(method, path, **kwargs)
            assert response.status_code == status, (
                method,
                path,
                response.status_code,
                response.text,
            )
            if response.content:
                return response.json()

        yield request


@pytest.fixture(scope="session")
def login(api):
    def authenticate(credentials):
        tokens = api("POST", "auth/login", json=credentials)
        return partial(api, headers={"Authorization": f"Bearer {tokens['access_token']}"})

    return authenticate


@pytest.fixture(scope="session")
def admin(login, admin_credentials):
    return login(admin_credentials)


@pytest.fixture
def register_student(api):
    def register():
        credentials = {"username": f"student_{uuid4().hex}", "password": secrets.token_urlsafe(24)}
        api(
            "POST",
            "auth/register",
            status=201,
            json={**credentials, "first_name": "Python", "last_name": "Student"},
        )
        return credentials

    return register


@pytest.fixture
def draft(admin):
    course = admin("POST", "admin/courses", status=201, json={"title": f"Python {uuid4().hex}"})
    lessons = [
        admin(
            "POST",
            f"admin/courses/{course['id']}/lessons",
            status=201,
            json={"title": title, "content": content, "position": position},
        )
        for position, title, content in (
            (1, "Lists", "A list is mutable."),
            (2, "Tuples", "A tuple is immutable."),
        )
    ]
    add_question(admin, lessons[0], "Which collection is mutable?", ["list", "tuple"])
    return course, *lessons


@pytest.fixture
def published(admin, draft):
    course, _, _ = draft
    publish(admin, course)
    return draft
