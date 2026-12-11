#!/usr/bin/env bash
set -euo pipefail
mkdir -p reports/security
# Delete previous output before even attempting to initialize either tool.
rm -f reports/security/{bandit,semgrep,semgrep-tests,semgrep-paths}.json \
    reports/security/{bandit,semgrep}.sarif reports/security/{bandit,semgrep}.exit \
    reports/security/{static,static.tmp}.html \
    reports/security/semgrep-paths-junit.xml reports/security/static.exit
trap 'printf "%s\n" "$?" > reports/security/static.exit' EXIT
sources=()
for manifest in services/*/pyproject.toml libs/*/pyproject.toml; do
    [[ -f "$manifest" && -d "${manifest%/pyproject.toml}/src" ]] || continue
    sources+=("${manifest%/pyproject.toml}/src")
done
if [[ ${#sources[@]} == 0 ]]; then
    echo 'No workspace src directories found' >&2
    exit 1
fi
status=0
bandit_status=0
uv run --locked --group security bandit -r "${sources[@]}" \
    -f sarif -o reports/security/bandit.sarif || bandit_status=$?
printf '%s\n' "$bandit_status" > reports/security/bandit.exit
if [[ "$bandit_status" != 0 ]]; then status=1; fi
# Isolated tool environment avoids coupling Semgrep's dependencies to the API's.
semgrep=(uvx --from semgrep==1.186.0 semgrep)
"${semgrep[@]}" --test --config tests/security/semgrep/rules.yml tests/security/semgrep/tests/auth.py \
    --metrics=off --disable-version-check --json > reports/security/semgrep-tests.json || status=1
# Native tests ignore paths; verify both inclusion and exclusion on real paths.
# Findings are expected in auth.py; the following check validates them explicitly.
"${semgrep[@]}" scan --config tests/security/semgrep/rules.yml \
    tests/security/semgrep/tests/auth.py tests/security/semgrep/tests/simulation.py \
    --no-git-ignore --metrics=off --disable-version-check --strict \
    --json-output reports/security/semgrep-paths.json || status=1
SEMGREP_PATH_REPORT=reports/security/semgrep-paths.json \
    uv run --locked --group security pytest -o addopts= tests/security/semgrep/test_paths.py \
    --junitxml=reports/security/semgrep-paths-junit.xml || status=1
semgrep_status=0
"${semgrep[@]}" scan --config tests/security/semgrep/rules.yml \
    --no-git-ignore --metrics=off --disable-version-check --error --strict \
    --json-output reports/security/semgrep.json --sarif-output reports/security/semgrep.sarif \
    "${sources[@]}" || semgrep_status=$?
printf '%s\n' "$semgrep_status" > reports/security/semgrep.exit
if [[ "$semgrep_status" != 0 ]]; then status=1; fi
# Render findings even when scanners fail the gate. Never publish a partial/stale HTML file.
if [[ -s reports/security/bandit.sarif && -s reports/security/semgrep.sarif ]] && \
    uv run --locked --group security-reporting sarif html --no-autotrim \
        --output reports/security/static.tmp.html \
        reports/security/bandit.sarif reports/security/semgrep.sarif; then
    mv reports/security/static.tmp.html reports/security/static.html
else
    rm -f reports/security/static.tmp.html
    status=1
fi
exit "$status"
