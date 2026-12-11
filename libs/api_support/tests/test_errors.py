import pytest
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from httpx import ASGITransport, AsyncClient
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from api_support.errors import conflict_handler, database_error_handler, validation_error_handler
from api_support.schemas import Schema

pytestmark = pytest.mark.anyio


async def test_database_errors_hide_internal_details():
    app = FastAPI()
    app.add_exception_handler(IntegrityError, conflict_handler)
    app.add_exception_handler(SQLAlchemyError, database_error_handler)

    @app.get("/conflict")
    async def conflict():
        raise IntegrityError("private query", {}, RuntimeError("private credential"))

    @app.get("/unavailable")
    async def unavailable():
        raise SQLAlchemyError("private credential")

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        for path, status in (("/conflict", 409), ("/unavailable", 503)):
            response = await client.get(path)
            assert response.status_code == status
            assert "private" not in response.text
            assert isinstance(response.json()["detail"], str)


@pytest.mark.parametrize("body", [b'{"value": NaN}', b'{"value": "\\ud800"}'])
async def test_validation_errors_are_json_safe_and_omit_rejected_input(body):
    class Payload(Schema):
        value: int

    app = FastAPI()
    app.add_exception_handler(RequestValidationError, validation_error_handler)

    @app.post("/")
    async def endpoint(payload: Payload):
        return payload

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            "/", content=body, headers={"Content-Type": "application/json"}
        )
    assert response.status_code == 422
    assert response.json()["detail"]
    assert all(set(error) == {"loc", "msg", "type"} for error in response.json()["detail"])
