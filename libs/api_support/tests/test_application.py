import pytest
from httpx import ASGITransport, AsyncClient
from starlette.middleware import Middleware
from starlette.middleware.trustedhost import TrustedHostMiddleware

from api_support.application import SecureFastAPI

pytestmark = pytest.mark.anyio


async def test_headers_cover_unhandled_errors_and_host_rejections():
    app = SecureFastAPI(
        middleware=[Middleware(TrustedHostMiddleware, allowed_hosts=["test"])],
    )

    @app.get("/failure")
    async def failure():
        raise RuntimeError("private detail")

    async with AsyncClient(
        transport=ASGITransport(app=app, raise_app_exceptions=False), base_url="https://test"
    ) as client:
        for path, headers, status in (
            ("/failure", {}, 500),
            ("/missing", {}, 404),
            ("/failure", {"Host": "untrusted"}, 400),
        ):
            response = await client.get(path, headers=headers)
            assert response.status_code == status
            assert response.headers["x-frame-options"] == "DENY"
            assert response.headers["x-content-type-options"] == "nosniff"
            assert response.headers["cache-control"] == "no-store"
            assert response.headers["strict-transport-security"] == "max-age=31536000"
            assert "private detail" not in response.text


@pytest.mark.parametrize("enabled", [True, False])
async def test_documentation_policy_uses_configured_paths(enabled):
    app = SecureFastAPI(
        docs_url="/reference",
        redoc_url="/reference-redoc",
        swagger_ui_oauth2_redirect_url="/reference/oauth",
        openapi_url="/schema.json" if enabled else None,
    )
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        for path in ("/reference", "/reference-redoc", "/reference/oauth"):
            response = await client.get(path)
            assert response.status_code == (200 if enabled else 404)
            assert ("'unsafe-inline'" in response.headers["content-security-policy"]) == enabled
            assert "strict-transport-security" not in response.headers
        response = await client.get("/api/v1/docs")
        assert "'unsafe-inline'" not in response.headers["content-security-policy"]
