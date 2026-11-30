"""Application assembly and lifecycle for app."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from redis.exceptions import RedisError
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.ext.asyncio import async_sessionmaker
from starlette.middleware import Middleware
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app.config import Settings
from app.database import create_database
from app.errors import conflict_handler, database_error_handler, validation_error_handler
from app.middleware import SecurityHeadersMiddleware
from app.routers.v1 import create_router


def rate_limit_unavailable(_request, _exc):
    return JSONResponse(
        status_code=503,
        content={"detail": "Request limiting service unavailable"},
        headers={"Retry-After": "5"},
    )


class SecureFastAPI(FastAPI):
    def build_middleware_stack(self):
        # Wrap Starlette's error middleware too, so unhandled 500s have headers.
        return SecurityHeadersMiddleware(super().build_middleware_stack())


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    # Initialize required resources before marking this instance ready.
    app.state.ready = True
    try:
        yield
    finally:
        app.state.ready = False
        await app.state.engine.dispose()


def create_app(*, settings: Settings | None = None) -> FastAPI:
    """Build an independent API instance; migrate explicitly before starting it."""
    settings = settings if settings is not None else Settings()
    app = SecureFastAPI(
        title="Учебная платформа",
        version="1.0.0",
        lifespan=lifespan,
        docs_url="/api/v1/docs" if settings.docs_enabled else None,
        redoc_url="/api/v1/redoc" if settings.docs_enabled else None,
        openapi_url="/api/v1/openapi.json" if settings.docs_enabled else None,
        swagger_ui_oauth2_redirect_url="/api/v1/docs/oauth2-redirect"
        if settings.docs_enabled
        else None,
        middleware=[
            Middleware(
                TrustedHostMiddleware, allowed_hosts=settings.allowed_hosts, www_redirect=False
            ),
        ],
        description="Courses, sequential lessons, automatic grading, progress, and personalized practice.",
    )
    app.add_exception_handler(RequestValidationError, validation_error_handler)
    app.add_exception_handler(IntegrityError, conflict_handler)
    app.add_exception_handler(SQLAlchemyError, database_error_handler)
    app.state.limiter = Limiter(
        key_func=get_remote_address,
        key_style="endpoint",
        default_limits=[settings.rate_limit_default],
        storage_uri=settings.rate_limit_storage_uri,
        storage_options={"socket_connect_timeout": 2, "socket_timeout": 2}
        if settings.rate_limit_storage_uri.startswith(("redis://", "rediss://"))
        else {},
        enabled=settings.rate_limit_enabled,
        headers_enabled=True,
        config_filename=str(Path(__file__).with_name("rate-limit.env")),
    )
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
    app.add_exception_handler(RedisError, rate_limit_unavailable)
    app.state.ready = False
    app.state.settings = settings
    app.state.engine = create_database(settings.database_url)
    app.state.sessions = async_sessionmaker(app.state.engine, expire_on_commit=False)
    app.include_router(create_router(app.state.limiter, settings))
    return app


app = create_app()
