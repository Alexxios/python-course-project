#!/usr/bin/env bash
set -euo pipefail
mkdir -p reports/security
status=0
uv run --locked --group security bandit -r services/app/src libs \
    -f json -o reports/security/bandit.json || status=1
# Isolated tool environment avoids coupling Semgrep's dependencies to the API's.
uvx --from semgrep==1.186.0 semgrep scan --config security/semgrep/rules.yml \
    --no-git-ignore --metrics=off --disable-version-check --error --strict \
    --json-output reports/security/semgrep.json services/app/src libs || status=1
exit "$status"
