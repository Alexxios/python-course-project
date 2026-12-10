FROM python:3.14-slim AS dependencies
COPY --from=ghcr.io/astral-sh/uv:0.13.4 /uv /bin/uv
WORKDIR /workspace
COPY . .
RUN uv export --locked --only-group security --no-emit-workspace --output-file /requirements.txt

FROM python:3.14-slim
COPY --from=ghcr.io/astral-sh/uv:0.13.4 /uv /bin/uv
COPY --from=dependencies /requirements.txt /requirements.txt
RUN uv pip install --system --require-hashes -r /requirements.txt
# No application source, package, database driver or database credentials.
# Tests and disposable accounts are mounted by Compose.
WORKDIR /tests/security
ENV PYTHONPATH=/tests/security PYTHONDONTWRITEBYTECODE=1
CMD ["pytest", "-c", "pytest.ini", "--confcutdir=/tests/security", "--junitxml=/zap/wrk/http-junit.xml"]
