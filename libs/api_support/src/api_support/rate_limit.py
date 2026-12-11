"""SlowAPI checks before dependencies, including FastAPI's nested router composition."""

from pathlib import Path

from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.routing import APIRoute
from slowapi import Limiter
from slowapi.util import get_remote_address
from starlette.concurrency import run_in_threadpool


class RateLimitedRoute(APIRoute):
    def get_route_handler(self):
        handler = super().get_route_handler()

        async def limited(request: Request):
            limiter = request.app.state.limiter
            if not limiter.enabled:
                return await handler(request)
            # Stock SlowAPIMiddleware only inspects top-level routes. FastAPI now
            # retains included routers, so enforce the same checks on the resolved route.
            # Redis I/O is synchronous in SlowAPI; keep it off the event loop.
            await run_in_threadpool(limiter._check_request_limit, request, self.endpoint, False)
            request.state._rate_limiting_complete = True
            response = await handler(request)
            await run_in_threadpool(
                limiter._inject_headers, response, request.state.view_rate_limit
            )
            return response

        return limited


def create_limiter(*, default_limit: str, storage_uri: str, enabled: bool = True) -> Limiter:
    """Build an independent limiter without reading the working directory's .env."""
    return Limiter(
        key_func=get_remote_address,
        key_style="endpoint",
        default_limits=[default_limit],
        storage_uri=storage_uri,
        storage_options={"socket_connect_timeout": 2, "socket_timeout": 2}
        if storage_uri.startswith(("redis://", "rediss://"))
        else {},
        enabled=enabled,
        headers_enabled=True,
        config_filename=str(Path(__file__).with_name("rate-limit.env")),
    )


def rate_limit_unavailable(_request, _exc):
    return JSONResponse(
        status_code=503,
        content={"detail": "Request limiting service unavailable"},
        headers={"Retry-After": "5"},
    )
