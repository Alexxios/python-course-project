"""Registration, authentication, single-use refresh families, and revocation."""

from fastapi import APIRouter, Request, Response
from fastapi.responses import JSONResponse
from slowapi import Limiter
from sqlalchemy import delete, select, update
from starlette.concurrency import run_in_threadpool

from api_support.rate_limit import RateLimitedRoute
from app.config import Settings
from app.dependencies import DB, Auth, CurrentUser, unauthorized
from app.models import AuthSession, User, now
from app.schemas import ChangePassword, Login, Refresh, Register, Tokens, UserView
from app.security import DUMMY_HASH, PASSWORD_HASH, issue_tokens, token_digest


async def register(payload: Register, db: DB, request: Request) -> User:
    user = User(
        username=payload.username,
        first_name=payload.first_name,
        last_name=payload.last_name,
        password_hash=(
            await run_in_threadpool(PASSWORD_HASH.hash, payload.password.get_secret_value())
        ),
        role="student",
    )
    db.add(user)
    await db.flush()
    return user


async def login(payload: Login, db: DB, request: Request) -> Tokens:
    user = await db.scalar(select(User).where(User.username == payload.username).with_for_update())
    valid = await run_in_threadpool(
        PASSWORD_HASH.verify,
        payload.password.get_secret_value(),
        user.password_hash if user else DUMMY_HASH,
    )
    if not valid or user is None:
        raise unauthorized()
    return await issue_tokens(db, user, request.app.state.settings)


async def refresh(payload: Refresh, db: DB, request: Request) -> Tokens | Response:
    digest = token_digest(payload.refresh_token)
    user_id = await db.scalar(select(AuthSession.user_id).where(AuthSession.refresh_hash == digest))
    if user_id is None:
        raise unauthorized()
    # Serialize login, refresh, logout and password/role changes in user -> session order.
    user = await db.scalar(select(User).where(User.id == user_id).with_for_update())
    auth = await db.scalar(select(AuthSession).where(AuthSession.refresh_hash == digest))
    if auth is None or user is None or auth.refresh_expires_at <= now():
        raise unauthorized()
    if auth.revoked_at is not None:
        await db.execute(delete(AuthSession).where(AuthSession.family_id == auth.family_id))
        # Return instead of raising so the request transaction commits the revocation.
        return JSONResponse(
            status_code=401,
            content={"detail": "Invalid or expired credentials"},
            headers={"WWW-Authenticate": "Bearer"},
        )
    consumed = await db.scalar(
        update(AuthSession)
        .where(AuthSession.id == auth.id, AuthSession.revoked_at.is_(None))
        .values(revoked_at=now())
        .returning(AuthSession.id)
    )
    if consumed is None:
        raise unauthorized()
    return await issue_tokens(
        db,
        user,
        request.app.state.settings,
        family_id=auth.family_id,
        refresh_expires_at=auth.refresh_expires_at,
    )


async def logout(auth: Auth, db: DB, request: Request) -> Response:
    await db.scalar(select(User.id).where(User.id == auth.user_id).with_for_update())
    # A refresh racing with logout cannot leave its replacement session alive.
    await db.execute(delete(AuthSession).where(AuthSession.family_id == auth.family_id))
    return Response(status_code=204)


async def change_password(
    payload: ChangePassword, user: CurrentUser, db: DB, request: Request
) -> Response:
    await db.refresh(user, with_for_update=True)
    if not (
        await run_in_threadpool(
            PASSWORD_HASH.verify, payload.current_password.get_secret_value(), user.password_hash
        )
    ):
        raise unauthorized()
    user.password_hash = await run_in_threadpool(
        PASSWORD_HASH.hash, payload.new_password.get_secret_value()
    )
    await db.execute(delete(AuthSession).where(AuthSession.user_id == user.id))
    return Response(status_code=204)


def create_router(limiter: Limiter, settings: Settings) -> APIRouter:
    """Bind decorators to this app's limiter so independent instances stay isolated."""
    router = APIRouter(route_class=RateLimitedRoute, prefix="/auth", tags=["authentication"])
    for path, endpoint, model, status_code, limit in (
        ("/register", register, UserView, 201, settings.rate_limit_auth),
        ("/login", login, Tokens, 200, settings.rate_limit_auth),
        ("/refresh", refresh, Tokens, 200, settings.rate_limit_refresh),
        ("/logout", logout, None, 204, settings.rate_limit_refresh),
        ("/change-password", change_password, None, 204, settings.rate_limit_auth),
    ):
        # Register explicit SlowAPI limits with its public decorator. The route
        # wrapper performs checks and header I/O in a worker thread, so retain
        # the original endpoint instead of executing SlowAPI's async wrapper.
        registered = limiter.limit(limit)(endpoint)
        router.add_api_route(
            path,
            registered.__wrapped__,
            methods=["POST"],
            response_model=model,
            status_code=status_code,
        )
    return router
