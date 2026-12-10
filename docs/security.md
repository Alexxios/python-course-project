# Assignment 9: authentication and security

The authentication/security assignment extends the main learning platform. Every router, including internal
health probes, is a child of `/api/v1`. The old `/v1` and `/health` URLs are removed.

## Access policy

Registration, login and refresh are the public authentication entry points. All
business routes, including the course catalog, require a valid bearer access token.
The business router applies authentication and write authorization centrally.

| Role | Read access | Write access |
| --- | --- | --- |
| `student` | Published catalog, own account and enrolled content | Enrollment, learning progress, submissions, own practice |
| `readonly` | Same resource/ownership checks as students | No business mutations |
| `admin` | Student resources plus administrative catalog | Course, lesson and question administration, plus learning operations |

Registration always creates a student and rejects a supplied role. Set a role
through the operator CLI; this revokes all of that user's sessions immediately:

```bash
uv run --package app python -m app set-role --username reader --role readonly
```

A read-only user can still log in, rotate tokens, change their password and log out.
Existing enrollments remain readable after a role change. The role does not grant
access to other users' data, draft courses or locked lessons.

Passwords use Argon2id with 12–128-character input bounds. Access and refresh tokens
are random, independent opaque credentials; only SHA-256 digests are stored.
Unknown-user and bad-password login errors are identical, including the password
verification work. Password operations run in worker threads.

Refresh rotates both tokens and retains the family's original absolute deadline.
Replaying a consumed refresh token revokes the entire family, including its latest
access/refresh pair. Clients must serialize refresh calls; two simultaneous calls
are treated as reuse and require a new login. Other login families are independent.
Logout revokes the family even if a refresh already passed authentication and is
waiting on a lock. Password and role changes revoke all sessions. Expired family
records are pruned when issuing tokens for that user.

Migration `0002_auth_hardening` preserves existing users and sessions. Apply it
before starting the new API (`python -m app init-db`). SQLite table rebuilds run
with foreign-key enforcement temporarily disabled on the migration connection,
validate all foreign keys before commit, and re-enable enforcement afterward.
Downgrade refuses to silently turn existing read-only accounts into writers.

## Request defenses

SlowAPI enforces limits per client IP and endpoint: 120 requests/minute by default,
5/minute for registration, login and password changes, and 30/minute for refresh
and logout. Exceeding a limit returns 429 with `Retry-After`. Checks run before body
validation and dependencies through `RateLimitedRoute`, because stock SlowAPI
middleware cannot resolve this FastAPI version's nested included routers.
Redis operations run in a worker thread; backend failures fail closed with 503.

| Setting | Default / use |
| --- | --- |
| `RATE_LIMIT_ENABLED` | `true` |
| `RATE_LIMIT_DEFAULT` | `120/minute` |
| `RATE_LIMIT_AUTH` | `5/minute` |
| `RATE_LIMIT_REFRESH` | `30/minute` |
| `RATE_LIMIT_STORAGE_URI` | `memory://` for one-process local development; Compose uses `redis://redis:6379/1` |
| `ALLOWED_HOSTS` | JSON array; local defaults only; configure the actual hostname for deployment |
| `DOCS_ENABLED` | `false`; enable explicitly for local Swagger/ReDoc/OpenAPI |
| `ACCESS_TOKEN_SECONDS` / `REFRESH_TOKEN_SECONDS` | `900` / `604800`; access expiry never exceeds the family deadline |

The API ignores forwarding headers unless Uvicorn trusts the connecting proxy.
The HTTPS overlay starts Uvicorn directly and sets `FORWARDED_ALLOW_IPS` to
nginx's explicit `TLS_PROXY_IP`. No runtime wrapper or DNS lookup script is used.
nginx replaces incoming
forwarding headers with the actual peer IP and TLS scheme; the API has no published
host port. Keep Redis on a private network and use a shared Redis service for
multiple API processes. Kubernetes examples require a `rate-limit-storage-uri`
Secret key and configured allowed hosts; probes supply `Host: localhost`.

All responses, including validation errors and unhandled 500s, receive `nosniff`,
frame denial, a restrictive CSP, no-referrer, restricted browser permissions, and
`Cache-Control: no-store`. HSTS is emitted only for HTTPS. Auth uses explicit bearer
headers, not ambient cookies; no cookie-based session or credentialed cross-origin
access is enabled. Developer docs have a separate CSP for their CDN assets and
inline bootstrap. Production docs are disabled.

Health probes are the operational exception to authentication and rate limits;
liveness must remain independent of Redis. They are versioned,
return only status, and are blocked at nginx. Probe the API internally from Compose
or Kubernetes. These endpoints are not part of the public business API.

## HTTPS with nginx

Requires Docker Compose 2.24.4 or later for the `!reset` port override. Generate an
untrusted local development certificate, then start the HTTPS stack:

```bash
bash scripts/dev-certificate.sh
docker compose --env-file .env.example \
  -f infra/docker-compose.yml -f infra/docker-compose.dev.yml \
  -f infra/docker-compose.https.yml up --build -d --wait nginx
curl --cacert infra/nginx/certs/fullchain.pem https://localhost:8443/api/v1/me
```

The last command should return 401. HTTP on port 8080 redirects with 308 to the
configured HTTPS hostname and port. Configure `SERVER_NAME`, `HTTP_PORT`,
`HTTPS_PORT`, and `BIND_ADDRESS` for deployment. Mount a CA-issued `fullchain.pem`
and `privkey.pem` through an absolute `TLS_CERT_DIR`; production certificates and
renewal are operator-managed. Reload nginx after renewal. The certificate helper
refuses to overwrite existing keys and generated certificates are ignored by Git
and the image build context.

Networks are scoped by the Compose project. The HTTPS proxy network is a normal
bridge so nginx can publish its HTTP/HTTPS ports. The API has no published port.
`TLS_PROXY_SUBNET` defaults to `172.30.90.0/24`, with nginx at `TLS_PROXY_IP`
(`172.30.90.10`); the same value configures Uvicorn's proxy trust. For concurrent
HTTPS stacks, set distinct project names, host ports, subnets and proxy addresses.
nginx waits for the API's health check and resolves its address through Docker DNS.

TLS 1.2 permits only ECDHE AEAD cipher suites; TLS 1.3 uses OpenSSL's modern default
suites. TLS 1.0/1.1, session tickets and early data are disabled. HSTS has a one-year
max-age. nginx limits bodies to 1 MiB, bounds request timeouts, disables compression,
returns JSON error bodies, adds headers even to its own errors, and hides upstream server/version information.
Access logs omit query strings and request/response bodies.

The base Compose stack's database credentials are development defaults. Configure
real database credentials and CA certificates before exposing an instance.

## Static analysis and dynamic tests

```bash
just security-static
just test services/app
just security-zap
```

Bandit scans runtime Python code without blanket rule exclusions. Semgrep 1.186.0
runs repository-owned rules for disabled TLS verification, debug servers, shell
execution, interpolated SQL, executable input, insecure token randomness,
unverified JWTs and unsafe deserialization. Both fail on findings or scanner errors.
Reports are written to `reports/security/`.

Both scanners discover every existing `services/*/src` and `libs/*/src` with a
workspace manifest. Bandit is resolved by `uv.lock` with `--locked`; Semgrep remains
in a separate, pinned `uvx` environment. Do not install Semgrep into the application's
environment. The current tool requirements were checked against
[Semgrep's package metadata](https://github.com/semgrep/semgrep/blob/v1.186.0/cli/pyproject.toml)
and [Bandit's installation guide](https://bandit.readthedocs.io/en/latest/start.html);
no tool version upgrade was required.

The static command also runs positive/negative fixtures for all eight custom rules
using [Semgrep's native annotations](https://semgrep.dev/docs/writing-rules/testing-rules).
Because native rule tests ignore rule paths, a separate scan verifies both that
token randomness in `auth.py` is flagged and ordinary simulation randomness outside
`auth.py`/`security.py` is allowed. TLS and JWT
diagnostics are distinct. Old JSON files are deleted before invoking either tool;
`static.exit` records the run outcome even when tool startup fails.

ZAP uses a separate Compose project with temporary PostgreSQL data and no host
ports. The runner seeds administrator, student and read-only accounts, published
content, enrollments, completed lessons and practice quizzes. It verifies the HTTPS
redirect, headers, request-size limit, private probes, role restrictions, TLS 1.2/1.3
success and TLS 1.0/1.1 rejection before scanning.
The scanner and target use an internal network with outbound access disabled.
`DAST_SUBNET` defaults to `172.30.91.0/24`; nginx and Uvicorn share the explicit
`DAST_PROXY_IP` (`172.30.91.10`). These are separate from the development HTTPS
network; override both for concurrent scans. The target image is unique to the run
by default; `DAST_IMAGE` can
explicitly select a prebuilt image for iterative scans.

The scanner image is pinned by digest and starts with `-silent` to use its bundled
add-ons without downloading updates. Each scanner process has a 20-minute timeout.
Three OpenAPI-driven active scans cover public authentication, student operations
and administrator operations through nginx. Authenticated specifications omit
session lifecycle endpoints so the scanner cannot log itself out; API regression
tests cover their successful and adversarial behavior. Disposable bearer tokens
are injected only for the nginx target. DAST limits are deliberately raised so
scanner requests reach application logic; normal limits, malformed input and
spoofed forwarding headers are tested separately. Specs are exported offline while
production schema endpoints remain disabled. ZAP's packaged scanner accepts the
self-signed test endpoint; the TLS smoke tests verify the generated certificate.

The runner fails on warnings, findings, setup failures and scanner errors. Only DOM-based XSS is excluded because production
serves JSON with docs disabled; reflected XSS and server-side injection rules remain
enabled. Timestamp disclosure is informational because UTC lifecycle timestamps
are documented API response fields. There are no blanket alert suppressions. Reports include HTML, JSON, Markdown, edge
check results and container logs under `reports/security/zap/`. Temporary credential
files and the entire disposable stack are removed on exit. Active scanning mutates
test data: the script has a fixed local target and cannot target a production URL.
For scan-policy-only iterations after building the current API image, use
`DAST_IMAGE=<your-current-test-image> ZAP_SKIP_BUILD=1 just security-zap`;
the default always builds the app. Use separate workspaces for concurrent scans
so their local `reports/security/zap` output directories do not overlap.
Normal PR/default-branch checks require static analysis through `checks.yml`.
ZAP also runs automatically for API/auth, library, nginx/Compose, security-test,
scanner, dependency and security-workflow changes, including deleted files. A
missing comparison base triggers a scan. Documentation-only changes can skip ZAP.
Run `just security-zap` locally, or dispatch **Security checks** with `zap` enabled.

Security tests and scanner policies live in `tests/security/`; Compose invariants
are pytest tests in `tests/test_infra.py`. The `prepare` container runs the HTTPS
pytest test against the live API, seeds disposable data, and fetches OpenAPI over
HTTP from that same API. It never imports `app.main` or constructs an ASGI app.
Only the isolated DAST target enables its internal schema; nginx blocks OpenAPI,
Swagger and ReDoc at the public edge. Ordinary pytest runs skip this live test;
`just security-zap` runs it before scanning and retains `edge-junit.xml`.
The Docker `security-tests` target includes locked test dependencies; the default
application image contains runtime dependencies only.

Reference documentation: [SlowAPI](https://slowapi.readthedocs.io/en/stable/),
[nginx TLS](https://nginx.org/en/docs/http/ngx_http_ssl_module.html),
[Bandit](https://bandit.readthedocs.io/en/latest/config.html),
[Semgrep CLI](https://semgrep.dev/docs/cli-reference),
[ZAP API scans](https://www.zaproxy.org/docs/docker/api-scan/), and
[ZAP authentication headers](https://www.zaproxy.org/docs/desktop/start/features/authentication/).
