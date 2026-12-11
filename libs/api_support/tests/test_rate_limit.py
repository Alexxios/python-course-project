import pytest
from fastapi import APIRouter, FastAPI, Request
from httpx import ASGITransport, AsyncClient
from redis.exceptions import RedisError
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from api_support.rate_limit import RateLimitedRoute, create_limiter, rate_limit_unavailable
from api_support.schemas import Schema

pytestmark = pytest.mark.anyio


def make_app(*, enabled=True):
    app = FastAPI()
    app.state.limiter = create_limiter(
        default_limit="1/minute", storage_uri="memory://", enabled=enabled
    )
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
    app.add_exception_handler(RedisError, rate_limit_unavailable)
    nested = APIRouter(route_class=RateLimitedRoute)

    class Payload(Schema):
        value: int

    @nested.post("/items/{item_id}")
    async def endpoint(item_id: int, payload: Payload, request: Request):
        return {"id": item_id, "value": payload.value}

    outer = APIRouter(prefix="/nested")
    outer.include_router(nested)
    app.include_router(outer)
    return app


async def test_nested_routes_limit_before_validation_and_share_limit_across_ids():
    async with AsyncClient(
        transport=ASGITransport(app=make_app()), base_url="http://test"
    ) as client:
        assert (await client.post("/nested/items/1", json={})).status_code == 422
        response = await client.post("/nested/items/2", json={"value": 1})
        assert response.status_code == 429
        assert "retry-after" in response.headers


async def test_instances_are_independent_and_success_has_rate_limit_headers():
    for app in (make_app(), make_app()):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.post("/nested/items/1", json={"value": 1})
            assert response.status_code == 200
            assert response.headers["x-ratelimit-remaining"] == "0"


async def test_disabled_limiter_allows_repeated_requests():
    async with AsyncClient(
        transport=ASGITransport(app=make_app(enabled=False)), base_url="http://test"
    ) as client:
        for _ in range(2):
            response = await client.post("/nested/items/1", json={"value": 1})
            assert response.status_code == 200
            assert "x-ratelimit-limit" not in response.headers


async def test_storage_failure_is_reported_without_internal_details(monkeypatch):
    app = make_app()

    def unavailable(*args, **kwargs):
        raise RedisError("private connection details")

    monkeypatch.setattr(app.state.limiter._storage, "incr", unavailable)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/nested/items/1", json={"value": 1})
    assert response.status_code == 503
    assert response.headers["retry-after"] == "5"
    assert "private" not in response.text


async def test_limiter_does_not_read_working_directory_dotenv(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    (tmp_path / ".env").write_text("RATELIMIT_ENABLED=false\nRATELIMIT_HEADERS_ENABLED=false\n")
    async with AsyncClient(
        transport=ASGITransport(app=make_app()), base_url="http://test"
    ) as client:
        assert (await client.post("/nested/items/1", json={"value": 1})).status_code == 200
        assert (await client.post("/nested/items/1", json={"value": 1})).status_code == 429
