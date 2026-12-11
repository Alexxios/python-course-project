# db_support

[![lint](https://img.shields.io/endpoint?url=https%3A//alexxios.github.io/python-course-project/reports/libs/db_support/badges/lint.json)](https://alexxios.github.io/python-course-project/reports/libs/db_support/)
[![tests](https://img.shields.io/endpoint?url=https%3A//alexxios.github.io/python-course-project/reports/libs/db_support/badges/tests.json)](https://alexxios.github.io/python-course-project/reports/libs/db_support/)
[![coverage](https://img.shields.io/endpoint?url=https%3A//alexxios.github.io/python-course-project/reports/libs/db_support/badges/coverage.json)](https://alexxios.github.io/python-course-project/reports/libs/db_support/)

Async SQLAlchemy engines, Alembic execution, and pagination.

- `db_support.engine.create_database(url)` creates an async SQLite or PostgreSQL
  engine. SQLite enables foreign keys and transactional DDL/savepoints.
- `db_support.migrations.upgrade_database(engine, config, revision="head")` runs
  caller-supplied Alembic migrations. The caller owns `script_location`, migration
  scripts and model metadata. SQLite foreign keys are checked before committing
  and enforcement is restored after failures.
- `db_support.pagination.page(session, statement, limit, offset)` returns
  `items`, `total`, `limit` and `offset`. The caller supplies filters and ordering;
  the total counts all matching rows before pagination.

The caller owns engine disposal and transaction boundaries. This package imports
neither FastAPI nor application models. Tests use independent SQLite databases;
the application's PostgreSQL tests also exercise the engine and migration runner.

Pants infers consumers from direct imports. Its `:member` target depends on
`:files`, so manifest and package-data changes also reach dependent services.

Run `just check libs/db_support` from the workspace root.
Manage runtime versions with `uv add <dependency>` from the repository root.
List dependency names and required extras without version bounds in this
library's `pyproject.toml`; the root manifest and shared lockfile control versions.
