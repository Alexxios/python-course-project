"""Exercise session and role boundaries exclusively through HTTPS."""

import pytest
from client import bearer, login


@pytest.mark.parametrize("path", ["/api/v1/me", "/api/v1/courses", "/api/v1/admin/courses"])
def test_anonymous_access_is_denied(client, path):
    assert client.get(path).status_code == 401


def test_login_and_logout_revoke_session(client, account):
    tokens = login(client, account)
    headers = bearer(tokens)
    assert client.get("/api/v1/me", headers=headers).status_code == 200
    assert client.post("/api/v1/auth/logout", headers=headers).status_code == 204
    assert client.get("/api/v1/me", headers=headers).status_code == 401
    response = client.post("/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert response.status_code == 401


def test_refresh_rotates_tokens_and_replay_revokes_family(client, account):
    original = login(client, account)
    response = client.post(
        "/api/v1/auth/refresh", json={"refresh_token": original["refresh_token"]}
    )
    assert response.status_code == 200
    rotated = response.json()
    assert client.get("/api/v1/me", headers=bearer(original)).status_code == 401
    assert client.get("/api/v1/me", headers=bearer(rotated)).status_code == 200
    replay = client.post("/api/v1/auth/refresh", json={"refresh_token": original["refresh_token"]})
    assert replay.status_code == 401
    assert client.get("/api/v1/me", headers=bearer(rotated)).status_code == 401


def test_wrong_password_is_rejected(client, account):
    response = client.post(
        "/api/v1/auth/login", json={**account, "password": "wrong-password-for-test"}
    )
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_readonly_account_can_read_but_cannot_write(client, role_headers, course):
    assert client.get("/api/v1/courses", headers=role_headers["readonly"]).status_code == 200
    response = client.post(
        f"/api/v1/courses/{course['course_id']}/enroll", headers=role_headers["readonly"]
    )
    assert response.status_code == 403


def test_student_cannot_administer(client, role_headers):
    assert client.get("/api/v1/admin/courses", headers=role_headers["student"]).status_code == 403


def test_administrator_can_administer(client, role_headers):
    assert client.get("/api/v1/admin/courses", headers=role_headers["admin"]).status_code == 200
