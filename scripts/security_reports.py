"""Publish native security reports with a small index of execution statuses."""

from __future__ import annotations

import json
import os
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path

STATIC_LEVELS = ("error", "warning", "note", "none", "unknown")
ZAP_LEVELS = ("high", "medium", "low", "informational", "unknown")
ZAP_ROLES = ("anonymous", "student", "admin")


def exit_code(path: Path) -> int | None:
    try:
        return int(path.read_text())
    except OSError, ValueError:
        return None


def status(path: Path) -> str:
    code = exit_code(path)
    return "Unavailable" if code is None else "Passed" if code == 0 else "Failed"


def scan_status(path: Path, valid: bool, *, zap: bool = False) -> str:
    code = exit_code(path)
    if code is None:
        return "Unavailable"
    if not valid:
        return "Error" if code else "Unavailable"
    outcomes = {0: "Passed", 1: "Failed"}
    if zap:
        outcomes[2] = "Warning"
    return outcomes.get(code, "Error")


def scanner(directory: Path, name: str) -> dict:
    counts = dict.fromkeys(STATIC_LEVELS, 0)
    execution_failed = False
    try:
        report = json.loads((directory / f"{name}.sarif").read_text())
        runs = report["runs"]
        if not isinstance(runs, list) or not runs:
            raise ValueError("Missing SARIF runs")
        for run in runs:
            results = run["results"]
            if not isinstance(results, list):
                raise ValueError("Missing SARIF results")
            rules = run.get("tool", {}).get("driver", {}).get("rules", [])
            by_id = {rule["id"]: rule for rule in rules}
            for result in results:
                rule = by_id.get(result.get("ruleId"), {})
                index = result.get("ruleIndex")
                if not rule and isinstance(index, int) and 0 <= index < len(rules):
                    rule = rules[index]
                # SARIF defaults to the rule's level, then warning when neither specifies it.
                level = result.get(
                    "level", rule.get("defaultConfiguration", {}).get("level", "warning")
                )
                counts[level if level in STATIC_LEVELS else "unknown"] += 1
            execution_failed |= any(
                invocation.get("executionSuccessful") is False
                for invocation in run.get("invocations", [])
            )
    except OSError, ValueError, KeyError, TypeError, AttributeError:
        counts = None
    valid = counts is not None
    findings = sum(counts.values()) if valid else None
    outcome = scan_status(directory / f"{name}.exit", valid)
    if execution_failed:
        outcome = "Error"
    if outcome == "Passed" and findings:
        outcome = "Findings"
    return {"name": name, "status": outcome, "findings": findings, "severities": counts}


def zap_scan(directory: Path, role: str, *, skipped: bool) -> dict:
    if skipped:
        return {"name": role, "status": "Skipped", "severities": None}
    counts = dict.fromkeys(ZAP_LEVELS, 0)
    try:
        report = json.loads((directory / f"{role}.json").read_text())
        sites = report["site"]
        if not isinstance(sites, list) or not sites:
            raise ValueError("Missing ZAP sites")
        for site in sites:
            alerts = site["alerts"]
            if not isinstance(alerts, list):
                raise ValueError("Missing ZAP alerts")
            for alert in alerts:
                level = {"3": "high", "2": "medium", "1": "low", "0": "informational"}.get(
                    str(alert.get("riskcode")), "unknown"
                )
                # Match the native report's alert groups, not the number of affected URLs.
                counts[level] += 1
    except OSError, ValueError, KeyError, TypeError, AttributeError:
        counts = None
    return {
        "name": role,
        "status": scan_status(directory / f"{role}.exit", counts is not None, zap=True),
        "severities": counts,
    }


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
    scans = [zap_scan(zap, role, skipped=skipped) for role in ZAP_ROLES]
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
        for role in ZAP_ROLES:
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
    context = {
        "scanners": rows,
        "zap_scans": scans,
        "static_levels": STATIC_LEVELS,
        "zap_levels": ZAP_LEVELS,
        "static_status": static_status,
        "zap_status": zap_status,
        "tests": tests,
        "files": public,
        "roles": ZAP_ROLES,
        "run_url": run_url,
        "revision": os.environ.get("GITHUB_SHA", "local working tree"),
    }
    for template, output in (
        ("security.html.jinja", "index.html"),
        ("security-comment.md.jinja", "comment.md"),
    ):
        (destination / output).write_text(environment.get_template(template).render(**context))
