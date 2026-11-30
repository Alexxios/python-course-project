"""Authorization and transport regression tests for assignment 9."""

import asyncio
import re

import pytest
from anyio import to_thread
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select, update

from app.__main__ import main
from app.models import AuthSession, now

pytestmark = pytest.mark.anyio


async def test_every_business_operation_requires_authentication(application, client):
    for path, operations in application.openapi()["paths"].items():
        if path.startswith(("/api/v1/auth/", "/api/v1/health/")):
            continue
        url = re.sub(r"\{[^}]+\}", "1", path)
        for method in operations:
            response = await client.request(method, url, json={})
            assert response.status_code == 401, (method, path, response.text)
            assert response.headers["www-authenticate"] == "Bearer"


async def test_readonly_can_read_but_cannot_mutate_any_business_resource(
    application, client, account_factory, course_factory
):
    _, headers, tokens = await account_factory("reader", "readonly")
    course, _, _ = await course_factory()
    assert (await client.get("/api/v1/courses", headers=headers)).status_code == 200
    assert (await client.get(f"/api/v1/courses/{course['id']}", headers=headers)).status_code == 200
    assert (await client.get("/api/v1/me", headers=headers)).json()["role"] == "readonly"
    for path, operations in application.openapi()["paths"].items():
        if path.startswith(("/api/v1/auth/", "/api/v1/health/")):
            continue
        for method in set(operations) - {"get", "head", "options"}:
            url = re.sub(r"\{[^}]+\}", "1", path)
            response = await client.request(method, url, headers=headers, json={})
            assert response.status_code == 403, (method, path, response.text)
    assert (await client.get("/api/v1/admin/courses", headers=headers)).status_code == 403
    replacement = await client.post(
        "/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]}
    )
    assert replacement.status_code == 200
    headers = {"Authorization": f"Bearer {replacement.json()['access_token']}"}
    assert (await client.post("/api/v1/auth/logout", headers=headers)).status_code == 204


async def test_role_change_revokes_tokens_and_cannot_be_self_assigned(
    application, client, account_factory, monkeypatch
):
    _, headers, tokens = await account_factory()
    monkeypatch.setenv("DATABASE_URL", application.state.settings.database_url)
    await to_thread.run_sync(main, ["set-role", "--username", "student", "--role", "readonly"])
    assert (await client.get("/api/v1/me", headers=headers)).status_code == 401
    assert (
        await client.post("/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    ).status_code == 401
    for role in ("admin", "readonly"):
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "username": "escalation",
                "first_name": "A",
                "last_name": "B",
                "password": "a long password",
                "role": role,
            },
        )
        assert response.status_code == 422


async def test_refresh_keeps_absolute_expiry_and_other_login_independent(
    application, client, account_factory, password
):
    identity, _, first = await account_factory()
    other = (
        await client.post(
            "/api/v1/auth/login",
            json={
                "username": "student",
                "password": password,
            },
        )
    ).json()
    other_headers = {"Authorization": f"Bearer {other['access_token']}"}
    deadline = now() + 120
    async with application.state.sessions.begin() as db:
        await db.execute(
            update(AuthSession)
            .where(AuthSession.user_id == identity)
            .values(refresh_expires_at=deadline)
        )
    replacement = (
        await client.post("/api/v1/auth/refresh", json={"refresh_token": first["refresh_token"]})
    ).json()
    assert 0 < replacement["expires_in"] <= 120
    async with application.state.sessions() as db:
        assert set(
            await db.scalars(
                select(AuthSession.refresh_expires_at).where(AuthSession.user_id == identity)
            )
        ) == {deadline}
    await client.post("/api/v1/auth/refresh", json={"refresh_token": first["refresh_token"]})
    assert (
        await client.get(
            "/api/v1/me", headers={"Authorization": f"Bearer {replacement['access_token']}"}
        )
    ).status_code == 401
    assert (await client.get("/api/v1/me", headers=other_headers)).status_code == 200


async def test_logout_racing_refresh_never_leaves_a_valid_session(client, account_factory):
    _, headers, tokens = await account_factory()
    logout, refresh = await asyncio.gather(
        client.post("/api/v1/auth/logout", headers=headers),
        client.post("/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]}),
    )
    assert logout.status_code in (204, 401)
    assert refresh.status_code in (200, 401)
    if logout.status_code == 204 and refresh.status_code == 200:
        assert (
            await client.get(
                "/api/v1/me", headers={"Authorization": f"Bearer {refresh.json()['access_token']}"}
            )
        ).status_code == 401


async def test_auth_limits_ignore_untrusted_forwarded_ips(application_factory):
    async with (
        application_factory(rate_limit_enabled=True, rate_limit_auth="2/minute") as app,
        AsyncClient(transport=ASGITransport(app=app), base_url="https://test") as client,
    ):
        for index in range(2):
            response = await client.post(
                "/api/v1/auth/login",
                json={"username": "missing", "password": "wrong"},
                headers={"X-Forwarded-For": f"192.0.2.{index}"},
            )
            assert response.status_code == 401
        limited = await client.post(
            "/api/v1/auth/login",
            json={"username": "missing", "password": "wrong"},
            headers={"X-Forwarded-For": "198.51.100.1"},
        )
        assert limited.status_code == 429
        assert int(limited.headers["retry-after"]) > 0
        assert limited.headers["cache-control"] == "no-store"
        assert limited.headers["strict-transport-security"] == "max-age=31536000"
        assert limited.headers["x-content-type-options"] == "nosniff"


async def test_default_limits_and_independent_instances(application_factory):
    for _ in range(2):
        async with (
            application_factory(rate_limit_enabled=True, rate_limit_default="1/minute") as app,
            AsyncClient(transport=ASGITransport(app=app), base_url="https://test") as client,
        ):
            assert (await client.get("/api/v1/courses")).status_code == 401
            assert (await client.get("/api/v1/courses")).status_code == 429


async def test_headers_cover_validation_not_found_host_rejection_and_unhandled_errors(application):
    @application.get("/api/v1/test-error", include_in_schema=False)
    async def error():
        raise RuntimeError("private error detail")

    async with AsyncClient(
        transport=ASGITransport(app=application, raise_app_exceptions=False),
        base_url="https://test",
    ) as client:
        for method, path, kwargs, expected in (
            ("GET", "/missing", {}, 404),
            ("GET", "/api/v1/me", {}, 401),
            ("POST", "/api/v1/auth/register", {"json": {}}, 422),
            ("GET", "/api/v1/health/live", {"headers": {"Host": "evil.example"}}, 400),
            ("GET", "/api/v1/test-error", {}, 500),
        ):
            response = await client.request(method, path, **kwargs)
            assert response.status_code == expected
            assert response.headers["x-frame-options"] == "DENY"
            assert response.headers["x-content-type-options"] == "nosniff"
            assert response.headers["referrer-policy"] == "no-referrer"
            assert response.headers["cache-control"] == "no-store"
            assert "frame-ancestors 'none'" in response.headers["content-security-policy"]
            assert "private error detail" not in response.text
    async with AsyncClient(
        transport=ASGITransport(app=application), base_url="http://test"
    ) as client:
        assert "strict-transport-security" not in (await client.get("/missing")).headers


async def test_documentation_is_opt_in_and_old_paths_are_gone(application_factory):
    async with (
        application_factory(docs_enabled=False) as app,
        AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client,
    ):
        for path in (
            "/v1/courses",
            "/health/live",
            "/docs",
            "/openapi.json",
            "/api/v1/docs",
            "/api/v1/openapi.json",
        ):
            assert (await client.get(path)).status_code == 404


async def test_limits_count_invalid_bodies_before_validation(application_factory):
    async with (
        application_factory(rate_limit_enabled=True, rate_limit_auth="1/minute") as app,
        AsyncClient(transport=ASGITransport(app=app), base_url="https://test") as client,
    ):
        assert (await client.post("/api/v1/auth/register", json={})).status_code == 422
        assert (await client.post("/api/v1/auth/register", json={})).status_code == 429


async def test_limiter_storage_failure_fails_closed(application_factory, monkeypatch):
    from redis.exceptions import ConnectionError as RedisConnectionError

    async with (
        application_factory(rate_limit_enabled=True) as app,
        AsyncClient(transport=ASGITransport(app=app), base_url="https://test") as client,
    ):

        def unavailable(*args, **kwargs):
            raise RedisConnectionError("private backend connection details")

        monkeypatch.setattr(app.state.limiter._storage, "incr", unavailable)
        response = await client.get("/api/v1/courses")
        assert response.status_code == 503
        assert "private backend" not in response.text
        assert response.headers["retry-after"] == "5"
        assert response.headers["x-content-type-options"] == "nosniff"
        assert (await client.get("/api/v1/health/live")).status_code == 200


async def test_resource_ids_cannot_bypass_endpoint_limit(application_factory):
    async with (
        application_factory(rate_limit_enabled=True, rate_limit_default="1/minute") as app,
        AsyncClient(transport=ASGITransport(app=app), base_url="https://test") as client,
    ):
        assert (await client.get("/api/v1/courses/1")).status_code == 401
        assert (await client.get("/api/v1/courses/2")).status_code == 429
