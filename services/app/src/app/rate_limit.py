"""SlowAPI checks before dependencies, including FastAPI's nested router composition."""

from fastapi import Request
from fastapi.routing import APIRoute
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
