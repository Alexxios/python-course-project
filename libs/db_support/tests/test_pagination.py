import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker

from db_support.pagination import page

pytestmark = pytest.mark.anyio


async def test_filtered_page_counts_all_matches_and_preserves_order(engine, record_model):
    sessions = async_sessionmaker(engine, expire_on_commit=False)
    async with sessions.begin() as session:
        session.add_all(record_model(id=i, label=str(i)) for i in range(1, 6))
    async with sessions() as session:
        statement = select(record_model).where(record_model.id > 1).order_by(record_model.id.desc())
        result = await page(session, statement, limit=2, offset=1)
        assert [item.id for item in result["items"]] == [4, 3]
        assert {k: v for k, v in result.items() if k != "items"} == {
            "total": 4,
            "limit": 2,
            "offset": 1,
        }
        assert await page(session, statement, limit=2, offset=10) == {
            "items": [],
            "total": 4,
            "limit": 2,
            "offset": 10,
        }
        assert await page(session, statement.where(record_model.id > 100), limit=2, offset=0) == {
            "items": [],
            "total": 0,
            "limit": 2,
            "offset": 0,
        }
