"""Exercise the CI path filter against real Git changes, including deletions."""

import os
import subprocess
from pathlib import Path

import pytest
import yaml

WORKFLOW = Path(__file__).resolve().parents[1] / ".github/workflows/security.yml"


@pytest.mark.parametrize(
    ("filename", "deleted", "expected"),
    [
        ("services/app/src/app/routers/v1/auth.py", False, "true"),
        ("services/app/src/app/security.py", True, "true"),
        ("libs/api_support/src/api_support/middleware.py", False, "true"),
        ("libs/db_support/src/db_support/engine.py", False, "true"),
        ("libs/api_support/src/api_support/rate-limit.env", True, "true"),
        ("infra/nginx/default.conf.template", False, "true"),
        ("infra/docker-compose.https.yml", True, "true"),
        ("tests/security/http/test_auth.py", False, "true"),
        ("uv.lock", False, "true"),
        ("docs/platform.md", False, "false"),
    ],
)
def test_security_changes_filter(tmp_path, filename, deleted, expected):
    def git(*args):
        return subprocess.check_output(
            [
                "git",
                "-c",
                "user.name=CI test",
                "-c",
                "user.email=ci@example.test",
                "-c",
                "commit.gpgsign=false",
                "-c",
                "core.hooksPath=/dev/null",
                *args,
            ],
            cwd=tmp_path,
            text=True,
            stderr=subprocess.PIPE,
        ).strip()

    git("init", "--quiet")
    path = tmp_path / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("before\n")
    git("add", ".")
    git("commit", "--quiet", "-m", "base")
    base = git("rev-parse", "HEAD")
    if deleted:
        path.unlink()
    else:
        path.write_text("after\n")
    git("add", "--all")
    git("commit", "--quiet", "-m", "change")
    workflow = yaml.safe_load(WORKFLOW.read_text())
    command = next(
        step["run"] for step in workflow["jobs"]["changes"]["steps"] if step.get("id") == "scope"
    )
    output = tmp_path / "output"
    subprocess.run(
        ["bash", "-euo", "pipefail", "-c", command],
        cwd=tmp_path,
        env={
            **os.environ,
            "EVENT_NAME": "pull_request",
            "MANUAL_ZAP": "",
            "BASE_REVISION": base,
            "GITHUB_OUTPUT": str(output),
        },
        check=True,
    )
    assert output.read_text() == f"zap={expected}\n"
