"""Application assembly and lifecycle for app."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from redis.exceptions import RedisError
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.ext.asyncio import async_sessionmaker
from starlette.middleware import Middleware
from starlette.middleware.trustedhost import TrustedHostMiddleware

from api_support.application import SecureFastAPI
from api_support.errors import conflict_handler, database_error_handler, validation_error_handler
from api_support.rate_limit import create_limiter, rate_limit_unavailable
from app.config import Settings
from app.observability import HttpTelemetry, HttpTelemetryMiddleware
from app.routers.v1 import create_router
from db_support.engine import create_database


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    # Initialize required resources before marking this instance ready.
    try:
        with app.state.telemetry.run(app.state.settings):
            app.state.ready = True
            yield
    finally:
        app.state.ready = False
        await app.state.engine.dispose()


def create_app(*, settings: Settings | None = None) -> FastAPI:
    """Build an independent API instance; migrate explicitly before starting it."""
    settings = settings if settings is not None else Settings()
    telemetry = HttpTelemetry()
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
    app.state.limiter = create_limiter(
        default_limit=settings.rate_limit_default,
        storage_uri=settings.rate_limit_storage_uri,
        enabled=settings.rate_limit_enabled,
    )
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
    app.add_exception_handler(RedisError, rate_limit_unavailable)
    app.state.ready = False
    app.state.settings = settings
    app.state.telemetry = telemetry
    if settings.metrics_port or settings.otel_exporter_otlp_logs_endpoint:
        app.add_middleware(HttpTelemetryMiddleware, telemetry=telemetry)
    app.state.engine = create_database(settings.database_url)
    app.state.sessions = async_sessionmaker(app.state.engine, expire_on_commit=False)
    app.include_router(create_router(app.state.limiter, settings))
    return app


app = create_app()
