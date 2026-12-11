"""Count and fetch a page from a SQLAlchemy select statement."""

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession


async def page(db: AsyncSession, statement, limit: int, offset: int) -> dict:
    total = await db.scalar(select(func.count()).select_from(statement.order_by(None).subquery()))
    return {
        "items": list(await db.scalars(statement.limit(limit).offset(offset))),
        "total": total,
        "limit": limit,
        "offset": offset,
    }
