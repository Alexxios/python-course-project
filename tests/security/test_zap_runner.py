"""Failed DAST setup must remove stale reports and clean only its own stack."""

import os
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "scripts/security-zap.sh"


@pytest.fixture
def stand(tmp_path):
    nginx = tmp_path / "infra/nginx"
    nginx.mkdir(parents=True)
    for name in ("nginx.conf", "default.conf.template", "error.json"):
        (nginx / name).write_text("fixture")
    (tmp_path / "tests/security").mkdir(parents=True)
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    (scripts / "dev-certificate.sh").write_text("exit 0\n")
    reports = tmp_path / "reports/security/zap"
    reports.mkdir(parents=True)
    for name in (
        "anonymous.json",
        "anonymous.exit",
        "tokens.json",
        "containers.log",
        "exit-code.txt",
    ):
        (reports / name).write_text("stale")
    binaries = tmp_path / "bin"
    binaries.mkdir()
    docker = binaries / "docker"
    environment = {
        key: value for key, value in os.environ.items() if not key.startswith(("DAST_", "ZAP_"))
    }
    environment.update(
        {
            "PATH": f"{binaries}:{os.environ['PATH']}",
            "CALLS": str(tmp_path / "calls"),
        }
    )
    return reports, docker, environment


def test_failed_build_cleans_up_and_keeps_failure_status(tmp_path, stand):
    reports, docker, environment = stand
    docker.write_text(
        '#!/bin/sh\nprintf "%s\\n" "$*" >> "$CALLS"\n'
        'case "$*" in *" build api checks") exit 2;; esac\nexit 0\n'
    )
    docker.chmod(0o755)
    result = subprocess.run(
        ["bash", str(SCRIPT)],
        cwd=tmp_path,
        env=environment,
        check=False,
    )
    assert result.returncode == 2
    assert (reports / "exit-code.txt").read_text() == "2\n"
    assert not (reports / "anonymous.json").exists()
    assert not (reports / "anonymous.exit").exists()
    assert not (reports / "tokens.json").exists()
    assert (reports / "containers.log").read_text() != "stale"
    calls = (tmp_path / "calls").read_text().splitlines()
    assert any("down --volumes --remove-orphans" in call for call in calls)
    assert all(
        call.startswith(("compose -p learning-zap-", "image rm learning-zap-")) for call in calls
    )


def test_each_scan_retains_its_own_exit_code_and_does_not_stop_later_scans(tmp_path, stand):
    reports, docker, environment = stand
    docker.write_text(
        '#!/bin/sh\nprintf "%s\\n" "$*" >> "$CALLS"\n'
        'case "$*" in *" zap student") exit 2;; *" zap admin") exit 3;; esac\nexit 0\n'
    )
    docker.chmod(0o755)
    result = subprocess.run(["bash", str(SCRIPT)], cwd=tmp_path, env=environment, check=False)
    assert result.returncode == 1
    assert (reports / "exit-code.txt").read_text() == "1\n"
    for role, code in (("anonymous", 0), ("student", 2), ("admin", 3)):
        assert (reports / f"{role}.exit").read_text() == f"{code}\n"
