"""Publish native security reports with a small index of execution statuses."""

from __future__ import annotations

import json
import os
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path


def status(path: Path) -> str:
    try:
        code = int(path.read_text())
    except OSError, ValueError:
        return "Unavailable"
    return "Passed" if code == 0 else "Failed"


def scanner(directory: Path, name: str) -> dict:
    try:
        report = json.loads((directory / f"{name}.sarif").read_text())
        runs = report["runs"]
        findings = sum(len(run["results"]) for run in runs) if runs else None
        valid = bool(runs)
    except OSError, ValueError, KeyError, TypeError:
        findings, valid = None, False
    outcome = status(directory / f"{name}.exit") if valid else "Unavailable"
    if outcome == "Passed" and findings:
        outcome = "Findings"
    return {"name": name, "status": outcome, "findings": findings}


def http_tests(path: Path) -> dict:
    try:
        cases = list(ET.parse(path).iter("testcase"))
    except OSError, ET.ParseError:
        cases = []
    failed = sum(
        case.find("failure") is not None or case.find("error") is not None for case in cases
    )
    skipped = sum(case.find("skipped") is not None for case in cases)
    outcome = "Unavailable" if not cases else "Failed" if failed else "Passed"
    if cases and skipped == len(cases):
        outcome = "Skipped"
    return {
        "status": outcome,
        "passed": len(cases) - failed - skipped,
        "failed": failed,
        "skipped": skipped,
    }


def build_security(environment, reports: Path) -> None:
    staging = os.environ.get("SECURITY_INPUT")
    destination = reports / "security"
    static = Path(staging) / "security-static" if staging else destination
    zap = Path(staging) / "security-zap" if staging else destination / "zap"
    skipped = os.environ.get("SECURITY_ZAP_SELECTED") == "false"
    rows = [scanner(static, name) for name in ("bandit", "semgrep")]
    static_status = status(static / "static.exit")
    zap_status = "Skipped" if skipped else status(zap / "exit-code.txt")
    tests = http_tests(zap / "http-junit.xml") if not skipped else None

    # CI downloads raw artifacts outside the public tree. Only these report files
    # may enter Pages; logs, credentials, OpenAPI fixtures and rule tests stay out.
    public = {}
    for name in ("static.html", "bandit.sarif", "semgrep.sarif", "semgrep.json"):
        if (static / name).is_file():
            public[name] = static / name
    if not skipped:
        for role in ("anonymous", "student", "admin"):
            for extension in ("html", "md"):
                name = f"{role}.{extension}"
                if (zap / name).is_file():
                    public[f"zap/{name}"] = zap / name
        if (zap / "http-junit.xml").is_file():
            public["zap/http-junit.xml"] = zap / "http-junit.xml"
    if staging:
        shutil.rmtree(destination, ignore_errors=True)
    destination.mkdir(parents=True, exist_ok=True)
    for name, source in public.items():
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if source.resolve() != target.resolve():
            shutil.copyfile(source, target)
    run_id = os.environ.get("GITHUB_RUN_ID")
    run_url = (
        f"{os.environ['GITHUB_SERVER_URL']}/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{run_id}"
        if run_id
        else None
    )
    (destination / "index.html").write_text(
        environment.get_template("security.html.jinja").render(
            scanners=rows,
            static_status=static_status,
            zap_status=zap_status,
            tests=tests,
            files=public,
            roles=("anonymous", "student", "admin"),
            run_url=run_url,
            revision=os.environ.get("GITHUB_SHA", "local working tree"),
        )
    )
