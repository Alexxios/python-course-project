import pytest
from alembic.config import Config
from sqlalchemy import inspect, text
from sqlalchemy.exc import IntegrityError

from db_support.migrations import upgrade_database

pytestmark = pytest.mark.anyio


@pytest.fixture
def migration_config(tmp_path):
    scripts = tmp_path / "migrations"
    versions = scripts / "versions"
    versions.mkdir(parents=True)
    (scripts / "env.py").write_text(
        "from alembic import context\n"
        "context.configure(connection=context.config.attributes['connection'])\n"
        "with context.begin_transaction():\n"
        "    context.run_migrations()\n"
    )
    (versions / "0001_probe.py").write_text(
        "from alembic import op\n"
        "import sqlalchemy as sa\n"
        "revision = '0001'\n"
        "down_revision = None\n"
        "def upgrade():\n"
        "    op.create_table('probe', sa.Column('id', sa.Integer, primary_key=True))\n"
    )
    config = Config()
    config.set_main_option("script_location", str(scripts))
    return config


async def test_supplied_migrations_are_applied_once(engine, migration_config):
    await upgrade_database(engine, migration_config, revision="0001")
    await upgrade_database(engine, migration_config)
    async with engine.connect() as connection:
        assert await connection.scalar(text("SELECT version_num FROM alembic_version")) == "0001"
        assert await connection.scalar(text("PRAGMA foreign_keys")) == 1
        tables = await connection.run_sync(lambda sync: inspect(sync).get_table_names())
        assert "probe" in tables


async def test_invalid_migration_rolls_back_and_restores_foreign_keys(engine, migration_config):
    from pathlib import Path

    versions = Path(migration_config.get_main_option("script_location")) / "versions"
    (versions / "0002_orphan.py").write_text(
        "from alembic import op\n"
        "revision = '0002'\n"
        "down_revision = '0001'\n"
        "def upgrade():\n"
        "    op.execute('INSERT INTO children (record_id) VALUES (999)')\n"
    )
    with pytest.raises(RuntimeError, match="invalid foreign keys"):
        await upgrade_database(engine, migration_config)

    async with engine.connect() as connection:
        assert await connection.scalar(text("PRAGMA foreign_keys")) == 1
        assert await connection.scalar(text("SELECT COUNT(*) FROM children")) == 0
        tables = await connection.run_sync(lambda sync: inspect(sync).get_table_names())
        assert "probe" not in tables
    with pytest.raises(IntegrityError):
        async with engine.begin() as connection:
            await connection.execute(text("INSERT INTO children (record_id) VALUES (999)"))
