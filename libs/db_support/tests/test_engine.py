import pytest
from sqlalchemy import inspect, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import async_sessionmaker

from db_support.engine import create_database

pytestmark = pytest.mark.anyio


async def test_transactions_and_savepoints(engine, record_model):
    sessions = async_sessionmaker(engine)
    async with sessions.begin() as session:
        session.add(record_model(label="retained"))
        with pytest.raises(RuntimeError, match="savepoint"):
            async with session.begin_nested():
                session.add(record_model(label="discarded"))
                await session.flush()
                raise RuntimeError("savepoint")

    with pytest.raises(RuntimeError, match="transaction"):
        async with sessions.begin() as session:
            session.add(record_model(label="also discarded"))
            await session.flush()
            raise RuntimeError("transaction")

    async with sessions() as session:
        assert list(await session.scalars(select(record_model.label))) == ["retained"]


async def test_foreign_keys_and_transactional_ddl(engine):
    with pytest.raises(IntegrityError):
        async with engine.begin() as connection:
            await connection.execute(text("INSERT INTO children (record_id) VALUES (999)"))

    async with engine.connect() as connection:
        async with connection.begin() as transaction:
            await connection.execute(text("CREATE TABLE rolled_back (id INTEGER PRIMARY KEY)"))
            await transaction.rollback()
        tables = await connection.run_sync(lambda sync: inspect(sync).get_table_names())
        assert "rolled_back" not in tables


async def test_postgresql_url_preserves_connection_options():
    engine = create_database(
        "postgresql://test:test@localhost/example?options=-csearch_path%3Ddemo"
    )
    try:
        assert engine.url.drivername == "postgresql+psycopg"
        assert engine.url.query["options"] == "-csearch_path=demo"
        assert engine.url.database == "example"
    finally:
        await engine.dispose()
