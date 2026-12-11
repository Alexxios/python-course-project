"""Scanner initialization failure must fail CI and discard previous reports."""

import os
import subprocess
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "scripts/security-static.sh"


def test_scanner_startup_failure_discards_reports_and_scans_all_members(tmp_path):
    for member in ("services/app", "services/other", "libs/shared"):
        (tmp_path / member / "src").mkdir(parents=True)
        (tmp_path / member / "pyproject.toml").touch()
    reports = tmp_path / "reports/security"
    reports.mkdir(parents=True)
    for name in ("bandit", "semgrep", "semgrep-tests", "semgrep-paths"):
        (reports / f"{name}.json").write_text("old successful report")
    for name in ("bandit.sarif", "semgrep.sarif", "static.html", "static.tmp.html"):
        (reports / name).write_text("old successful report")
    binaries = tmp_path / "bin"
    binaries.mkdir()
    for name in ("uv", "uvx"):
        binary = binaries / name
        binary.write_text('#!/bin/sh\nprintf "%s\\n" "$@" >> "$CALLS"\nexit 2\n')
        binary.chmod(0o755)
    result = subprocess.run(
        ["bash", str(SCRIPT)],
        cwd=tmp_path,
        env={
            **os.environ,
            "PATH": f"{binaries}:{os.environ['PATH']}",
            "CALLS": str(tmp_path / "calls"),
        },
        check=False,
    )
    assert result.returncode == 1
    assert (reports / "static.exit").read_text().strip() == "1"
    assert not (reports / "bandit.json").exists()
    assert not (reports / "semgrep.json").exists()
    assert not (reports / "semgrep-paths.json").exists()
    for name in ("bandit.sarif", "semgrep.sarif", "static.html", "static.tmp.html"):
        assert not (reports / name).exists()
    for name in ("bandit", "semgrep"):
        assert (reports / f"{name}.exit").read_text() == "2\n"
    assert (reports / "semgrep-tests.json").read_text() == ""
    calls = (tmp_path / "calls").read_text().splitlines()
    for source in ("services/app/src", "services/other/src", "libs/shared/src"):
        assert calls.count(source) == 2  # Bandit and Semgrep both see every member.
