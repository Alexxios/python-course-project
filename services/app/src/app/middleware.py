"""Security headers for normal responses and errors, without buffering bodies."""

from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send


class SecurityHeadersMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        async def secure_send(message: Message) -> None:
            if message["type"] == "http.response.start":
                headers = MutableHeaders(scope=message)
                headers["X-Content-Type-Options"] = "nosniff"
                headers["X-Frame-Options"] = "DENY"
                headers["Referrer-Policy"] = "no-referrer"
                headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
                headers["Cache-Control"] = "no-store"
                headers["Pragma"] = "no-cache"
                policy = "default-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"
                # Explicitly enabled developer docs need their bundled inline bootstrap and CDN assets.
                if scope["path"] in {
                    "/api/v1/docs",
                    "/api/v1/redoc",
                    "/api/v1/docs/oauth2-redirect",
                }:
                    policy = (
                        "default-src 'none'; frame-ancestors 'none'; base-uri 'none'; "
                        "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
                        "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com; "
                        "font-src https://fonts.gstatic.com; img-src 'self' data: https://fastapi.tiangolo.com; "
                        "connect-src 'self'; worker-src blob:"
                    )
                headers["Content-Security-Policy"] = policy
                if scope.get("scheme") == "https":
                    headers["Strict-Transport-Security"] = "max-age=31536000"
            await send(message)

        await self.app(scope, receive, secure_send)
