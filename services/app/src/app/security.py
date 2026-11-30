"""Argon2 password hashes and independently revocable opaque bearer tokens."""

import hashlib
import secrets

from pwdlib import PasswordHash
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import Settings
from app.models import AuthSession, User, now
from app.schemas import Tokens

PASSWORD_HASH = PasswordHash.recommended()
# Equalize password verification work for unknown users without a stored credential.
DUMMY_HASH = PASSWORD_HASH.hash(secrets.token_urlsafe(32))


def token_digest(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


async def issue_tokens(
    session: AsyncSession,
    user: User,
    settings: Settings,
    *,
    family_id: str | None = None,
    refresh_expires_at: int | None = None,
) -> Tokens:
    access = secrets.token_urlsafe(32)
    refresh = secrets.token_urlsafe(48)
    timestamp = now()
    refresh_deadline = refresh_expires_at or timestamp + settings.refresh_token_seconds
    access_lifetime = min(settings.access_token_seconds, refresh_deadline - timestamp)
    await session.execute(
        delete(AuthSession).where(
            AuthSession.user_id == user.id, AuthSession.refresh_expires_at <= timestamp
        )
    )
    session.add(
        AuthSession(
            user_id=user.id,
            access_hash=token_digest(access),
            refresh_hash=token_digest(refresh),
            family_id=family_id or secrets.token_hex(32),
            access_expires_at=timestamp + access_lifetime,
            refresh_expires_at=refresh_deadline,
        )
    )
    await session.flush()
    return Tokens(access_token=access, refresh_token=refresh, expires_in=access_lifetime)
