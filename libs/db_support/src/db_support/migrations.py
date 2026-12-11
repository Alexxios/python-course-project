"""Run caller-supplied Alembic migrations on an async engine."""

from alembic import command
from alembic.config import Config
from sqlalchemy import Connection
from sqlalchemy.ext.asyncio import AsyncEngine


async def upgrade_database(engine: AsyncEngine, config: Config, revision: str = "head") -> None:
    def upgrade(connection: Connection) -> None:
        config.attributes["connection"] = connection
        command.upgrade(config, revision)

    async with engine.connect() as connection:
        sqlite = connection.dialect.name == "sqlite"

        def sqlite_foreign_keys(sync: Connection, enabled: bool) -> None:
            # PRAGMA must run outside a transaction. Batch migrations rebuild tables;
            # otherwise DROP users either fails or cascades into existing child rows.
            sync.connection.dbapi_connection.execute(
                "PRAGMA foreign_keys=ON" if enabled else "PRAGMA foreign_keys=OFF"
            )

        if sqlite:
            await connection.run_sync(sqlite_foreign_keys, False)
        try:
            async with connection.begin():
                await connection.run_sync(upgrade)
                if sqlite:
                    violations = (
                        await connection.exec_driver_sql("PRAGMA foreign_key_check")
                    ).all()
                    if violations:
                        raise RuntimeError("Migration would leave invalid foreign keys")
        finally:
            if sqlite:
                await connection.run_sync(sqlite_foreign_keys, True)
