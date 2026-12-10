"""Failed DAST setup must remove stale reports and clean only its own stack."""

import os
import subprocess
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "scripts/security-zap.sh"


def test_failed_build_cleans_up_and_keeps_failure_status(tmp_path):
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
    for name in ("anonymous.json", "tokens.json", "containers.log", "exit-code.txt"):
        (reports / name).write_text("stale")
    binaries = tmp_path / "bin"
    binaries.mkdir()
    docker = binaries / "docker"
    docker.write_text(
        '#!/bin/sh\nprintf "%s\\n" "$*" >> "$CALLS"\n'
        'case "$*" in *" build api checks") exit 2;; esac\nexit 0\n'
    )
    docker.chmod(0o755)
    environment = {
        key: value for key, value in os.environ.items() if not key.startswith(("DAST_", "ZAP_"))
    }
    result = subprocess.run(
        ["bash", str(SCRIPT)],
        cwd=tmp_path,
        env={
            **environment,
            "PATH": f"{binaries}:{os.environ['PATH']}",
            "CALLS": str(tmp_path / "calls"),
        },
        check=False,
    )
    assert result.returncode == 2
    assert (reports / "exit-code.txt").read_text() == "2\n"
    assert not (reports / "anonymous.json").exists()
    assert not (reports / "tokens.json").exists()
    assert (reports / "containers.log").read_text() != "stale"
    calls = (tmp_path / "calls").read_text().splitlines()
    assert any("down --volumes --remove-orphans" in call for call in calls)
    assert all(
        call.startswith(("compose -p learning-zap-", "image rm learning-zap-")) for call in calls
    )
