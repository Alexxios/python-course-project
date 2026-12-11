"""Application-specific Alembic configuration for the API and CLI."""

from pathlib import Path

from alembic.config import Config
from sqlalchemy.ext.asyncio import AsyncEngine

from db_support.migrations import upgrade_database as upgrade


def migration_config() -> Config:
    config = Config()
    config.set_main_option("script_location", str(Path(__file__).with_name("migrations")))
    return config


async def upgrade_database(engine: AsyncEngine) -> None:
    await upgrade(engine, migration_config())
