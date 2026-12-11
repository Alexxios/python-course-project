"""HTTP adapters for SQLAlchemy sessions."""

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession


async def get_or_404[T](db: AsyncSession, model: type[T], identity: int) -> T:
    record = await db.get(model, identity)
    if record is None:
        raise HTTPException(404, "Resource not found")
    return record
