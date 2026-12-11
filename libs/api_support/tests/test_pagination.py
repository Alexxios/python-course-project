import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from api_support.pagination import Limit, Offset, Page

pytestmark = pytest.mark.anyio


async def test_pagination_contract_and_bounds():
    app = FastAPI()

    @app.get("/", response_model=Page[int])
    async def endpoint(limit: Limit = 20, offset: Offset = 0):
        return {"items": [1], "total": 1, "limit": limit, "offset": offset}

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/")
        assert response.json() == {"items": [1], "total": 1, "limit": 20, "offset": 0}
        for query in ("limit=0", "limit=101", "offset=-1", "offset=2147483648"):
            assert (await client.get(f"/?{query}")).status_code == 422
        assert (await client.get("/?limit=100&offset=2147483647")).status_code == 200
