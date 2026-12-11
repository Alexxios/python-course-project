import pytest
from sqlalchemy import ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from db_support.engine import create_database


class Base(DeclarativeBase):
    pass


class Record(Base):
    __tablename__ = "records"

    id: Mapped[int] = mapped_column(primary_key=True)
    label: Mapped[str]


class Child(Base):
    __tablename__ = "children"

    id: Mapped[int] = mapped_column(primary_key=True)
    record_id: Mapped[int] = mapped_column(ForeignKey("records.id"))


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
def record_model():
    return Record


@pytest.fixture(params=["memory", "file"])
async def engine(request, tmp_path, anyio_backend):
    database = ":memory:" if request.param == "memory" else tmp_path / "test.sqlite3"
    engine = create_database(f"sqlite:///{database}")
    try:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)
        yield engine
    finally:
        await engine.dispose()
