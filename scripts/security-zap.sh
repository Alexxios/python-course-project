#!/usr/bin/env bash
set -euo pipefail
# A unique project name ensures teardown cannot touch the developer's stack.
project="learning-zap-$$-$(date +%s)"
export DAST_CERT_DIR DAST_MOUNT_DIR DAST_IMAGE
DAST_CERT_DIR=""
DAST_MOUNT_DIR=""
remove_image=0
if [[ -z "${DAST_IMAGE:-}" ]]; then remove_image=1; fi
DAST_IMAGE=${DAST_IMAGE:-$project:local}
compose=(docker compose -p "$project" -f infra/docker-compose.security.yml)
mkdir -p reports/security/zap
# Clear old output before setup, including logs and any interrupted-run credentials.
rm -f reports/security/zap/{anonymous,student,admin}.{html,json,md} \
    reports/security/zap/*-openapi.json reports/security/zap/edge-checks.json \
    reports/security/zap/{exit-code.txt,containers.log,tokens.json,edge-junit.xml}
cleanup() {
    exit_code=$?
    # Cleanup must continue even when one teardown/report-copy command fails.
    set +e
    if [[ -n "$DAST_CERT_DIR" && -n "$DAST_MOUNT_DIR" ]]; then
        "${compose[@]}" logs --no-color > reports/security/zap/containers.log 2>&1
        "${compose[@]}" down --volumes --remove-orphans || exit_code=1
    fi
    if [[ -d "$DAST_MOUNT_DIR/reports" ]]; then
        rm -f "$DAST_MOUNT_DIR/reports/tokens.json" || exit_code=1
        cp -R "$DAST_MOUNT_DIR/reports/." reports/security/zap/ || exit_code=1
    fi
    rm -f reports/security/zap/tokens.json
    [[ -z "$DAST_CERT_DIR" ]] || rm -rf "$DAST_CERT_DIR"
    [[ -z "$DAST_MOUNT_DIR" ]] || rm -rf "$DAST_MOUNT_DIR"
    if [[ "$remove_image" == 1 ]]; then docker image rm "$DAST_IMAGE" > /dev/null 2>&1; fi
    printf '%s\n' "$exit_code" > reports/security/zap/exit-code.txt
    exit "$exit_code"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
# Stage mounts outside protected macOS Documents; never copy host secrets.
DAST_CERT_DIR=$(mktemp -d /tmp/learning-zap-cert.XXXXXX)
DAST_MOUNT_DIR=$(mktemp -d /tmp/learning-zap-mount.XXXXXX)
cp infra/nginx/error.json "$DAST_MOUNT_DIR/error.json"
cp infra/nginx/nginx.conf "$DAST_MOUNT_DIR/nginx.conf"
cp infra/nginx/default.conf.template "$DAST_MOUNT_DIR/default.conf.template"
cp -R tests/security "$DAST_MOUNT_DIR/security"
mkdir "$DAST_MOUNT_DIR/reports"
chmod 755 "$DAST_MOUNT_DIR"
chmod 777 "$DAST_MOUNT_DIR/reports"
bash scripts/dev-certificate.sh "$DAST_CERT_DIR"
if [[ "${ZAP_SKIP_BUILD:-0}" == 1 ]]; then
    docker image inspect "$DAST_IMAGE" > /dev/null
else
    "${compose[@]}" build api
fi
"${compose[@]}" up --no-build -d --wait nginx
"${compose[@]}" exec -T nginx nginx -t
"${compose[@]}" run --rm --no-deps prepare
status=0
for role in anonymous student admin; do
    "${compose[@]}" run --rm --no-deps zap "$role" || status=1
done
exit "$status"
