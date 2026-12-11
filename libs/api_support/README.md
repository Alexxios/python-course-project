# api_support

[![lint](https://img.shields.io/endpoint?url=https%3A//alexxios.github.io/python-course-project/reports/libs/api_support/badges/lint.json)](https://alexxios.github.io/python-course-project/reports/libs/api_support/)
[![tests](https://img.shields.io/endpoint?url=https%3A//alexxios.github.io/python-course-project/reports/libs/api_support/badges/tests.json)](https://alexxios.github.io/python-course-project/reports/libs/api_support/)
[![coverage](https://img.shields.io/endpoint?url=https%3A//alexxios.github.io/python-course-project/reports/libs/api_support/badges/coverage.json)](https://alexxios.github.io/python-course-project/reports/libs/api_support/)

Reusable FastAPI security, errors, and API contracts.

- `api_support.application.SecureFastAPI` adds security headers to every HTTP
  response, including unhandled errors. Documentation CSP exceptions use the
  application's configured documentation URLs.
- `api_support.middleware.SecurityHeadersMiddleware` can also wrap an ASGI app
  directly, with an explicit `docs_paths` collection.
- `api_support.rate_limit` provides `RateLimitedRoute`, `create_limiter` and the
  `rate_limit_unavailable` handler. Set `app.state.limiter` to the created limiter,
  register the SlowAPI and storage-error handlers, and use `RateLimitedRoute` for
  protected routes. Checks run before dependencies and request validation;
  synchronous storage calls run in worker threads. The packaged `rate-limit.env`
  prevents implicit loading of the working directory's `.env`.
- `api_support.errors` provides validation, integrity-conflict and database-error
  handlers. Register them using `app.add_exception_handler`.
- `api_support.database.get_or_404(session, model, identity)` translates a missing
  ORM record to HTTP 404. Authorization remains the caller's responsibility.
- `api_support.pagination` provides `Limit`, `Offset` and `Page[T]`.
- `api_support.schemas.Schema` forbids extra fields and supports ORM attributes;
  `api_support.validation` provides `safe_text` and `utf8_secret` validators.

This package owns no application settings, sessions or authentication rules and
imports neither `app` nor `db_support`. Its tests run without a database server.
Pants infers consumers from direct imports; the `:files` dependency includes
`rate-limit.env`, package metadata and documentation.

Run `just check libs/api_support` from the workspace root.
Manage runtime versions with `uv add <dependency>` from the repository root.
List dependency names and required extras without version bounds in this
library's `pyproject.toml`; the root manifest and shared lockfile control versions.
