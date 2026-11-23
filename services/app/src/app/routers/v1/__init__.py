"""One API version with centrally enforced business authorization."""

from fastapi import APIRouter, Depends
from slowapi import Limiter

from app.config import Settings
from app.dependencies import require_business_access
from app.routers.health import router as health_router
from app.routers.v1.admin import router as admin_router
from app.routers.v1.auth import create_router as create_auth_router
from app.routers.v1.learning import router as learning_router
from app.routers.v1.practice import router as practice_router


def create_router(limiter: Limiter, settings: Settings) -> APIRouter:
    router = APIRouter(
        prefix="/api/v1",
        responses={
            400: {"description": "Undecodable request body"},
            401: {"description": "Authentication required"},
            403: {"description": "Insufficient access or lesson locked"},
            404: {"description": "Resource not found"},
            409: {"description": "Duplicate resource or invalid state transition"},
            429: {"description": "Rate limit exceeded; retry after the indicated delay"},
            502: {"description": "AI generation failed"},
            503: {"description": "Database or configured service unavailable"},
        },
    )
    router.include_router(create_auth_router(limiter, settings))
    router.include_router(health_router)
    protected = APIRouter(dependencies=[Depends(require_business_access)])
    for child_router in (admin_router, learning_router, practice_router):
        protected.include_router(child_router)
    router.include_router(protected)
    return router
