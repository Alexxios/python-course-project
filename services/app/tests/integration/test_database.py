import pytest
from sqlalchemy import inspect, select, text
from sqlalchemy.exc import IntegrityError

from app.models import Lesson, User

pytestmark = pytest.mark.anyio


def user(username):
    return User(
        username=username,
        first_name="Test",
        last_name="User",
        password_hash="test-hash",
    )


async def test_failed_transaction_rolls_back_flushed_changes(application):
    with pytest.raises(RuntimeError, match="abort transaction"):
        async with application.state.sessions.begin() as session:
            session.add(user("rolled_back"))
            await session.flush()
            raise RuntimeError("abort transaction")

    async with application.state.sessions() as session:
        assert await session.scalar(select(User.id)) is None


async def test_savepoint_rollback_preserves_outer_transaction(application):
    async with application.state.sessions.begin() as session:
        session.add(user("retained"))
        await session.flush()
        with pytest.raises(RuntimeError, match="abort savepoint"):
            async with session.begin_nested():
                session.add(user("rolled_back"))
                await session.flush()
                raise RuntimeError("abort savepoint")

    async with application.state.sessions() as session:
        assert list(await session.scalars(select(User.username))) == ["retained"]


async def test_foreign_keys_reject_orphan_lessons(application):
    with pytest.raises(IntegrityError):
        async with application.state.sessions.begin() as session:
            session.add(
                Lesson(
                    course_id=2147483647,
                    title="Orphan",
                    description="",
                    content="No parent course exists.",
                    position=1,
                )
            )
            await session.flush()


async def test_schema_changes_are_transactional(application):
    async with application.state.engine.connect() as connection:
        transaction = await connection.begin()
        await connection.execute(text("CREATE TABLE rollback_probe (id INTEGER PRIMARY KEY)"))
        await transaction.rollback()
        tables = await connection.run_sync(lambda sync: inspect(sync).get_table_names())
    assert "rollback_probe" not in tables


async def test_sqlite_upgrade_preserves_existing_users_sessions_and_course_links(tmp_path):
    from alembic import command

    from app.database import migration_config, upgrade_database
    from app.models import AuthSession, Course
    from db_support.engine import create_database

    engine = create_database(f"sqlite+aiosqlite:///{tmp_path / 'upgrade.sqlite3'}")
    try:
        async with engine.begin() as connection:

            def previous_schema(sync):
                config = migration_config()
                config.attributes["connection"] = sync
                command.upgrade(config, "0001_learning_platform")

            await connection.run_sync(previous_schema)
            await connection.execute(
                text(
                    "INSERT INTO users (id, username, first_name, last_name, password_hash, role, created_at) VALUES (1, 'existing', 'A', 'B', 'hash', 'student', 1)"
                )
            )
            await connection.execute(
                text(
                    "INSERT INTO auth_sessions (id, user_id, access_hash, refresh_hash, access_expires_at, refresh_expires_at) VALUES (1, 1, 'access', 'refresh', 100, 200)"
                )
            )
            await connection.execute(
                text(
                    "INSERT INTO courses (id, title, description, published, passing_score, author_id, created_at) VALUES (1, 'Existing', '', false, 70, 1, 1)"
                )
            )
        await upgrade_database(engine)
        async with engine.connect() as connection:
            assert await connection.scalar(select(User.username)) == "existing"
            assert await connection.scalar(select(AuthSession.family_id)) == "refresh"
            assert await connection.scalar(select(Course.author_id)) == 1
            assert await connection.scalar(text("PRAGMA foreign_keys")) == 1
            assert (await connection.execute(text("PRAGMA foreign_key_check"))).all() == []
    finally:
        await engine.dispose()
