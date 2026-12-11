"""Exercise the Pages dispatch/wait step against delayed visibility and failures."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

WORKFLOW = Path(__file__).resolve().parents[1] / ".github/workflows/pull-request.yml"


@pytest.fixture
def deployment(tmp_path):
    commands = tmp_path / "commands.jsonl"
    gh = tmp_path / "gh"
    gh.write_text(
        f"#!{sys.executable}\n"
        "import json, os, sys\n"
        "from pathlib import Path\n"
        "args = sys.argv[1:]\n"
        "log = Path(os.environ['COMMAND_LOG'])\n"
        "previous = [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []\n"
        "with log.open('a') as output:\n"
        "    output.write(json.dumps(args) + '\\n')\n"
        "if args[0] == 'api' and '--method' in args:\n"
        "    print(os.environ.get('DISPATCH_RUN_ID', '123456'))\n"
        "    sys.exit(int(os.environ.get('DISPATCH_EXIT', '0')))\n"
        "if args[0] == 'api':\n"
        "    lookups = sum(call[0] == 'api' and '--method' not in call for call in previous)\n"
        "    statuses = json.loads(os.environ['LOOKUP_STATUSES'])\n"
        "    status = statuses[min(lookups, len(statuses) - 1)]\n"
        "    if status != 200:\n"
        "        print(f'gh: lookup failed (HTTP {status})', file=sys.stderr)\n"
        "        sys.exit(1)\n"
        "    sys.exit(0)\n"
        "if args[:2] == ['run', 'watch']:\n"
        "    sys.exit(int(os.environ.get('WATCH_EXIT', '0')))\n"
        "sys.exit('Unexpected gh command')\n"
    )
    gh.chmod(0o755)
    sleep = tmp_path / "sleep"
    sleep.write_text(
        f"#!{sys.executable}\n"
        "import json, os, sys\n"
        "with open(os.environ['COMMAND_LOG'], 'a') as output:\n"
        "    output.write(json.dumps(['sleep', *sys.argv[1:]]) + '\\n')\n"
    )
    sleep.chmod(0o755)
    workflow = yaml.safe_load(WORKFLOW.read_text())
    command = next(
        step["run"] for step in workflow["jobs"]["summary"]["steps"] if step.get("id") == "deploy"
    )

    def run(statuses, **overrides):
        result = subprocess.run(
            ["bash", "-euo", "pipefail", "-c", command],
            cwd=tmp_path,
            env={
                **os.environ,
                "PATH": f"{tmp_path}{os.pathsep}{os.environ['PATH']}",
                "GH_REPO": "example/repo",
                "DEFAULT_BRANCH": "main",
                "RUNNER_TEMP": str(tmp_path),
                "COMMAND_LOG": str(commands),
                "LOOKUP_STATUSES": json.dumps(statuses),
                **overrides,
            },
            text=True,
            capture_output=True,
        )
        return result, [json.loads(line) for line in commands.read_text().splitlines()]

    return run


@pytest.mark.parametrize("statuses", [[200], [404, 404, 200]])
def test_dispatch_waits_for_visibility_then_watches_the_exact_run(deployment, statuses):
    result, calls = deployment(statuses)
    assert result.returncode == 0, result.stderr
    dispatches = [call for call in calls if "--method" in call]
    assert len(dispatches) == 1
    assert "repos/example/repo/actions/workflows/pages.yml/dispatches" in dispatches[0]
    assert "ref=main" in dispatches[0]
    lookups = [call for call in calls if call[0] == "api" and "--method" not in call]
    assert len(lookups) == len(statuses)
    assert all(
        "repos/example/repo/actions/runs/123456?exclude_pull_requests=true" in call
        for call in lookups
    )
    assert calls.count(["sleep", "5"]) == len(statuses) - 1
    assert calls[-1] == ["run", "watch", "123456", "--exit-status", "--interval", "5"]


@pytest.mark.parametrize(("statuses", "lookups"), [([404], 12), ([403], 1), ([500], 1)])
def test_lookup_failure_is_bounded_and_never_starts_watcher(deployment, statuses, lookups):
    result, calls = deployment(statuses)
    assert result.returncode != 0
    assert "Could not read the dispatched Pages run" in result.stdout
    assert f"HTTP {statuses[-1]}" in result.stderr
    assert sum(call[0] == "api" and "--method" not in call for call in calls) == lookups
    assert calls.count(["sleep", "5"]) == lookups - 1
    assert not any(call[0] == "run" for call in calls)


def test_unsuccessful_deployment_is_not_hidden_by_visibility_retry(deployment):
    result, calls = deployment([404, 200], WATCH_EXIT="1")
    assert result.returncode == 1
    assert calls[-1][:2] == ["run", "watch"]


@pytest.mark.parametrize("run_id", ["", "null", "0", "invalid"])
def test_invalid_dispatch_id_does_not_start_lookup(deployment, run_id):
    result, calls = deployment([200], DISPATCH_RUN_ID=run_id)
    assert result.returncode != 0
    assert "did not return a valid workflow run ID" in result.stdout
    assert len(calls) == 1


def test_failed_dispatch_is_not_retried(deployment):
    result, calls = deployment([200], DISPATCH_EXIT="1")
    assert result.returncode == 1
    assert len(calls) == 1
