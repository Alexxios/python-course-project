#!/usr/bin/env bash
set -euo pipefail
# A unique project name ensures teardown cannot touch the developer's stack.
project="assignment9-zap-$$"
export DAST_CERT_DIR DAST_MOUNT_DIR
DAST_CERT_DIR=$(mktemp -d)
# Stage bind mounts outside protected macOS Documents folders; Docker builds still
# stream the repository as their build context. No host secrets are copied.
DAST_MOUNT_DIR=$(mktemp -d)
cp infra/nginx/error.json "$DAST_MOUNT_DIR/error.json"
cp infra/nginx/nginx.conf "$DAST_MOUNT_DIR/nginx.conf"
cp infra/nginx/default.conf.template "$DAST_MOUNT_DIR/default.conf.template"
cp -R security "$DAST_MOUNT_DIR/security"
mkdir "$DAST_MOUNT_DIR/reports"
chmod 755 "$DAST_MOUNT_DIR"
chmod 777 "$DAST_MOUNT_DIR/reports"
compose=(docker compose -p "$project" -f infra/docker-compose.security.yml)
mkdir -p reports/security/zap
# Do not present an older successful report if a subsequent run fails during setup.
rm -f reports/security/zap/{anonymous,student,admin}.{html,json,md} \
    reports/security/zap/*-openapi.json reports/security/zap/edge-checks.json \
    reports/security/zap/exit-code.txt
cleanup() {
    exit_code=$?
    "${compose[@]}" logs --no-color > reports/security/zap/containers.log 2>&1 || true
    "${compose[@]}" down --volumes --remove-orphans || true
    rm -f "$DAST_MOUNT_DIR/reports/tokens.json"
    cp -R "$DAST_MOUNT_DIR/reports/." reports/security/zap/
    rm -f reports/security/zap/tokens.json
    rm -rf "$DAST_CERT_DIR" "$DAST_MOUNT_DIR"
    printf '%s\n' "$exit_code" > reports/security/zap/exit-code.txt
}
trap cleanup EXIT
bash scripts/dev-certificate.sh "$DAST_CERT_DIR"
if [[ "${ZAP_SKIP_BUILD:-0}" == 1 ]]; then
    docker image inspect learning-platform-security:local > /dev/null
else
    "${compose[@]}" build api
fi
"${compose[@]}" up --no-build -d nginx
"${compose[@]}" exec -T nginx nginx -t
"${compose[@]}" run --rm --no-deps prepare
status=0
for role in anonymous student admin; do
    "${compose[@]}" run --rm --no-deps zap "$role" || status=1
done
exit "$status"
