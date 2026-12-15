# Infrastructure

## Local stack

Run `just check-infra` (pytest in `tests/test_infra.py`) to validate the base, development, HTTPS and isolated
security configurations without starting containers. CI uses this same command.
Compose validates the custom YAML tags in the HTTPS and OrbStack overlays.
The HTTPS check verifies that the API has no host port.

Start PostgreSQL, Redis, Prometheus, Loki, and Grafana from the workspace root.
`just bootstrap` creates `.env` from `.env.example` if it is missing:

```bash
just bootstrap
docker compose --env-file .env -f infra/docker-compose.yml up -d --wait
```

| Service | Local address | Purpose / defaults |
| --- | --- | --- |
| PostgreSQL | `127.0.0.1:5432` | Application database. Database, user, and password default to `app`. |
| Redis | `127.0.0.1:6379` | Cache, task broker, or other application state. No password in the local starter. |
| Prometheus | <http://localhost:9090> | Metrics storage; check scrape targets at `/targets`. |
| Loki | Internal `loki:3100` | Stores API operation logs for Grafana. |
| Grafana | <http://localhost:3000> | Dashboards; sign in with `admin` / `admin` and change the password on first login. |

All published ports bind to localhost. These credentials are local development
defaults. Edit `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`,
`POSTGRES_PORT`, `REDIS_PORT`, `PROMETHEUS_PORT`, and `GRAFANA_PORT` in `.env` to customize settings or
avoid host port conflicts. The `--env-file .env` option explicitly loads the
workspace settings even though the Compose files live under `infra/`.
Use a distinct `-p <project>` for each concurrent stack, along with distinct host
ports. Set distinct `APP_IMAGE` tags when concurrently building different revisions.
Docker allocates the base network. HTTPS stacks also need distinct
`TLS_PROXY_SUBNET` / `TLS_PROXY_IP` values for their explicit proxy trust configuration.

Named volumes preserve PostgreSQL data, Redis data, metrics, dashboards, and
Grafana's password across restarts. Redis enables append-only persistence.
The PostgreSQL volume mounts at `/var/lib/postgresql`, as required by the
[PostgreSQL 18+ image layout](https://hub.docker.com/_/postgres).
PostgreSQL's database/user/password settings initialize an empty volume; changing
them later requires updating the existing database as well.

Stop the infrastructure-only stack with:

```bash
docker compose --env-file .env -f infra/docker-compose.yml down
```

Adding `--volumes` also deletes all stored database, Redis, metrics, and Grafana data.

## Application stack

`docker-compose.dev.yml` adds the learning platform API and migration service to
the infrastructure stack. From the workspace root after `just bootstrap`, run:

```bash
docker compose --env-file .env -f infra/docker-compose.yml -f infra/docker-compose.dev.yml up --build -d api
docker compose --env-file .env -f infra/docker-compose.yml -f infra/docker-compose.dev.yml ps -a
docker compose --env-file .env -f infra/docker-compose.yml -f infra/docker-compose.dev.yml exec api \
  uv run --no-sync python -m app create-admin --username admin --first-name Admin --last-name User
```

The API and migration service build `services/app/Dockerfile` with the workspace
root as the build context. Both connect to the shared `postgres:5432` service,
whose data uses the existing `postgres-data` volume. Migrations wait for PostgreSQL
to become healthy; the API starts only after migrations finish successfully. The API listens on
`127.0.0.1:8000`; set `APP_PORT` in `.env` to change that port.

The final `api` starts the API with migrations, PostgreSQL, Redis for rate limits,
and Loki for operation logs. Omit `api` to include Prometheus and Grafana.

Inspect logs and stop the combined stack with:

```bash
docker compose --env-file .env -f infra/docker-compose.yml -f infra/docker-compose.dev.yml logs api migrate
docker compose --env-file .env -f infra/docker-compose.yml -f infra/docker-compose.dev.yml down
```

Stopping the stack retains its named volumes. The previous root `compose.yml`
used a separate `learning-platform` project and `learning-postgres-data` volume.
Existing data in that volume is not imported automatically into this stack's
`postgres-data` volume. If you used that stack, stop its containers before starting
this API to free the application port; retain its volume and export/restore the
database if you need those records.

## Database connections

With the default `.env`, applications running on the host can use
`postgresql://app:app@127.0.0.1:5432/app` and `redis://127.0.0.1:6379/0`.
Applications in the same Compose stack use `postgres:5432` and `redis:6379`;
host port overrides do not change these container ports. Adjust the credentials
and database in connection URLs when changing `.env`.

Manage the application's chosen database driver versions in the root manifest
and declare their unversioned names in its member dependencies,
and configure connections and migrations in the application. PostgreSQL and Redis
have health checks, so application services can wait for `service_healthy`, as the
migration service does in `docker-compose.dev.yml`.

For automated tests, Testcontainers fixtures create their own disposable databases
and return their connection details. Those tests can run independently of this
persistent development stack.

## Local monitoring

Start the application and monitoring services from the workspace root.

```bash
docker compose --env-file .env -f infra/docker-compose.yml -f infra/docker-compose.dev.yml up --build -d
```

With OrbStack, append `-f infra/docker-compose.orbstack.yml` before `up` to
package the monitoring configuration in the images. Set `APP_PORT` and
`POSTGRES_PORT` if the default host ports are occupied.

Open the [learning API dashboard](http://localhost:3000/d/learning-api) to see
request counts by operation and HTTP status, p95 latency over five minutes, and
recent request logs. Prometheus discovers the API in Docker DNS and scrapes
`api:9101/metrics` every 15 seconds. Loki receives batched HTTP operation logs
and keeps them in the `loki-data` volume. Successful health probes are omitted
from request telemetry. Failed probes appear alongside other errors.

For a quick check, open Swagger UI at `/api/v1/docs` and call the course catalog
at `/api/v1/courses`. Grafana Explore supports the following queries.

| Source | Query | Result |
| --- | --- | --- |
| Prometheus | `up{job="api"}` | Whether Prometheus can scrape the API |
| Prometheus | `sum by (operation, status) (learning_http_requests_total)` | Completed requests since API startup |
| Loki | `{service_name="learning-api"}` | Requests with the operation, HTTP status and duration |
| Loki | `{service_name="learning-api"} \| http_response_status_code >= 400` | Client and server errors |

## Kubernetes

The current deployment uses Docker Compose. The existing Kubernetes manifests
are examples; there is no Kubernetes release command in this assignment.

`just new-service <name>` creates `services/<name>/k8s/` with a Deployment,
ClusterIP Service, and Kustomize configuration. The defaults route Service port
80 to container port 80, use HTTP startup/readiness/liveness probes, and set CPU
and memory requests and limits. Each service README includes image build/push,
manifest preview, apply, rollout, and port-forward commands.

Startup and liveness request `/api/v1/health/live`; readiness requests `/api/v1/health/ready`.
The readiness endpoint returns 503 when application initialization is incomplete
or the instance has been marked unavailable. Add essential dependency checks to
readiness as needed; keep liveness independent of database availability.

Configure the service's image, environment, and resource needs before deploying.
For workers, replace the Uvicorn command in the Dockerfile, remove the Service
from the Kustomize resources, and remove or replace the HTTP port and probes.
The Compose databases and monitoring stack above remain local infrastructure;
configure cluster dependencies separately.

`infra/k8s/` is available for shared manifests and environment overlays referencing
the service configurations. `nginx/` contains the TLS reverse proxy configuration. See [Security](../docs/security.md)
for the HTTPS overlay, certificates, and isolated ZAP scans.
