# app

[![lint](https://img.shields.io/endpoint?url=https%3A//alexxios.github.io/python-course-project/reports/services/app/badges/lint.json)](https://alexxios.github.io/python-course-project/reports/services/app/)
[![tests](https://img.shields.io/endpoint?url=https%3A//alexxios.github.io/python-course-project/reports/services/app/badges/tests.json)](https://alexxios.github.io/python-course-project/reports/services/app/)
[![coverage](https://img.shields.io/endpoint?url=https%3A//alexxios.github.io/python-course-project/reports/services/app/badges/coverage.json)](https://alexxios.github.io/python-course-project/reports/services/app/)

Final project: **Учебная платформа**, a FastAPI backend under `/api/v1` with SQLAlchemy
and Alembic. It implements authentication, admin course/lesson/test CRUD,
sequential learning, automatic grading, private progress and grade history,
and personalized practice.

From the workspace root:

```bash
just bootstrap
uv run --package app python -m app init-db
uv run --package app python -m app create-admin --username admin --first-name Admin --last-name User
DOCS_ENABLED=true uv run --package app uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Open <http://127.0.0.1:8000/api/v1/docs>. The default database is `learning.sqlite3` in
the working directory. Export `DATABASE_URL` for a different SQLite path or a
`postgresql+psycopg://` connection. Run migrations explicitly before the server.
An administrator password is prompted securely; no default account is installed.

For containers, run from the workspace root after `just bootstrap`:

```bash
docker compose --env-file .env -f infra/docker-compose.yml -f infra/docker-compose.dev.yml up --build -d api
```

The application services in `infra/docker-compose.dev.yml` use the shared
PostgreSQL service from `infra/docker-compose.yml`, run migrations, and start the
API. The existing Dockerfile installs locked runtime dependencies and starts
Uvicorn on port 80. Compose publishes port 8000 on localhost. PostgreSQL data
lives in the infrastructure stack's `postgres-data` volume.

Database work uses SQLAlchemy async sessions with `aiosqlite` or psycopg.
AI requests use HTTPX `AsyncClient`; password work runs in worker threads.
Tests use AnyIO and HTTPX on one asyncio loop per test.

See the [API guide](../../docs/platform.md) for every endpoint, data model,
authorization and grading rules, and optional AI configuration. See the
[quickstart](../../docs/quickstart.md) for deployment and development commands.

## Structure

```text
src/app/
├── main.py             # Application assembly, /api/v1 router, and lifecycle
├── __main__.py         # Migration and administrator CLI
├── config.py           # Environment settings
├── database.py         # Application migration configuration
├── models.py           # SQLAlchemy entities
├── schemas.py          # Validated API contracts
├── dependencies.py     # Transactions, authentication, and authorization
├── security.py         # Password hashing and bearer tokens
├── learning.py         # Prerequisites, progress, and grading
├── practice.py         # Local and AI quiz generation
├── migrations/         # Packaged Alembic revisions
└── routers/
    ├── health.py       # Unversioned infrastructure probes
    └── v1/             # Versioned business API
        ├── __init__.py # /api/v1 prefix and router registration
        ├── auth.py
        ├── admin.py
        ├── learning.py
        └── practice.py
```

Shared components are installed from two workspace libraries:

- [`db_support`](../../libs/db_support/): async engines, execution of supplied
  Alembic migrations, and SQL pagination.
- [`api_support`](../../libs/api_support/): `SecureFastAPI`, security headers,
  rate limits, safe errors, database-to-HTTP lookup, pagination contracts and
  Unicode validators.

Import these components directly from their library modules. `app` owns its
models, migration scripts, settings, per-request transactions and authorization.
The libraries have no dependency on `app`. Both are declared as uv workspace
dependencies; Pants infers their source dependencies from these imports.

`tests/unit/` contains isolated unit tests, using mocks or patches for external
dependencies. `tests/integration/` exercises API, OpenAI, database, migration,
CLI, and concurrency behavior with PostgreSQL Testcontainers. OpenAI calls use
RESPX mocks and need no API key.

Both directories mirror the directory structure under `src/app/`. Tests for a
single source file are named `test_<source_filename>.py`, for example:

| Source | Tests |
| --- | --- |
| `src/app/learning.py` | `tests/unit/test_learning.py` |
| `src/app/database.py` | `tests/integration/test_database.py` |
| `src/app/routers/v1/auth.py` | `tests/integration/routers/v1/test_auth.py` |
| `src/app/migrations/versions/0001_learning_platform.py` | `tests/integration/migrations/versions/test_0001_learning_platform.py` |

`tests/conftest.py` configures Hypothesis for both suites.
`tests/integration/conftest.py` owns PostgreSQL database/client fixtures, and
`tests/integration/routers/v1/conftest.py` provides account and course factories.
Fixtures specific to a source module live in its test file.

`tests/e2e/` exercises publication, course completion, separate student accounts
and personalized practice through the API's published HTTP port. Pytest starts a
disposable stack using `infra/docker-compose.yml` and `infra/docker-compose.dev.yml`.
The publication scenario opens the app's Swagger UI in Chromium, which loads its
JavaScript and CSS from jsDelivr. Allure retains the video on both success and failure.
Run `just bootstrap` from the workspace root before the first run to install Chromium.

Run all three suites with `just test services/app`. To select a suite or source module:

```bash
cd services/app
uv run --package app pytest tests/unit
uv run --package app pytest tests/integration
uv run --package app pytest tests/e2e
uv run --package app pytest tests/integration/routers/v1/test_auth.py -k refresh
```

Run `just check services/app` for service lint and all three test suites, or `just check` for all scopes,
generated README validation, and documentation. The suite uses pytest, coverage,
Allure, Hypothesis, Schemathesis, and RESPX. Integration tests need a running
Docker daemon. Testcontainers starts one PostgreSQL container per test session
and removes it afterward. The image comes directly from `services.postgres.image`
in [infra/docker-compose.yml](../../infra/docker-compose.yml), so changing the
infrastructure image also updates the tests. Each test and generated fuzz example
gets its own schema, applies migrations, and drops the schema afterward.
The development Compose stack does not need to be running. Unit tests do not
require Docker.
See [Development tools](../../docs/tools.md#testing) for Colima socket setup.

Manage runtime version bounds in the root `pyproject.toml`. This member declares
dependency names and extras without bounds; the shared `uv.lock` controls the
resolved versions.

## Health and Kubernetes

`/api/v1/health/live` checks responsiveness. `/api/v1/health/ready` returns 503 unless the
lifecycle is ready and the database user table is accessible.

The supported deployment uses Docker Compose, which waits for the migration
service before starting the API. Existing Kubernetes manifests are examples only;
cluster provisioning and release automation are outside the current scope.
