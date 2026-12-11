"""Public reports must distinguish missing/failed scans and exclude private artifacts."""

import json
import os
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest
import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from scripts.security_reports import build_security, scanner, zap_scan


def comment_rows(text):
    root = ET.fromstring(f"<root>{text}</root>")
    return [["".join(cell.itertext()).strip() for cell in row] for row in root.findall(".//tr")]


@pytest.fixture
def report_tree(tmp_path, monkeypatch):
    source = tmp_path / "artifacts"
    static = source / "security-static"
    zap = source / "security-zap"
    static.mkdir(parents=True)
    zap.mkdir()
    monkeypatch.setenv("SECURITY_INPUT", str(source))
    monkeypatch.setenv("SECURITY_ZAP_SELECTED", "true")
    monkeypatch.setenv("GITHUB_SERVER_URL", "https://github.com")
    monkeypatch.setenv("GITHUB_REPOSITORY", "example/project")
    monkeypatch.setenv("GITHUB_RUN_ID", "123")
    monkeypatch.setenv("GITHUB_SHA", "<untrusted revision>")
    environment = Environment(
        loader=FileSystemLoader(Path(__file__).resolve().parents[2] / "templates/reports"),
        autoescape=True,
        undefined=StrictUndefined,
    )
    reports = tmp_path / "public"
    return environment, reports, static, zap


def test_publish_native_reports_without_logs_credentials_or_stale_files(report_tree):
    environment, reports, static, zap = report_tree
    for name in ("bandit", "semgrep"):
        (static / f"{name}.sarif").write_text(json.dumps({"runs": [{"results": []}]}))
        (static / f"{name}.exit").write_text("0")
    (static / "static.exit").write_text("0")
    (static / "static.html").write_text("native SARIF HTML")
    (static / "semgrep-paths.json").write_text("intentional test findings")
    (zap / "exit-code.txt").write_text("0")
    for role in ("anonymous", "student", "admin"):
        (zap / f"{role}.html").write_text(f"native {role} HTML")
        (zap / f"{role}.md").write_text(f"native {role} Markdown")
    (zap / "http-junit.xml").write_text('<testsuite><testcase name="TLS"/></testsuite>')
    for name in ("containers.log", "tokens.json", "admin-openapi.json", "admin.json"):
        (zap / name).write_text("not for Pages")
    output = reports / "security"
    output.mkdir(parents=True)
    (output / "old-secret.json").write_text("stale")

    build_security(environment, reports)

    public = {p.relative_to(output).as_posix() for p in output.rglob("*") if p.is_file()}
    assert public == {
        "index.html",
        "comment.md",
        "static.html",
        "bandit.sarif",
        "semgrep.sarif",
        "zap/http-junit.xml",
        *(
            f"zap/{role}.{ext}"
            for role in ("anonymous", "student", "admin")
            for ext in ("html", "md")
        ),
    }
    assert (output / "static.html").read_text() == "native SARIF HTML"
    html = (output / "index.html").read_text()
    assert "1 passed, 0 failed" in html
    assert "https://github.com/example/project/actions/runs/123" in html
    assert "&lt;untrusted revision&gt;" in html
    assert "<untrusted revision>" not in html
    markdown = (output / "comment.md").read_text()
    assert ["Bandit", "Passed", "0", "0", "0", "0", "0", "HTML"] in comment_rows(markdown)


@pytest.mark.parametrize("report", [None, "not JSON", '{"runs": []}'])
def test_missing_or_invalid_scanner_output_is_not_zero_findings(report_tree, report):
    environment, reports, static, _ = report_tree
    (static / "bandit.exit").write_text("0")
    if report is not None:
        (static / "bandit.sarif").write_text(report)
    build_security(environment, reports)
    html = (reports / "security/index.html").read_text()
    assert "<td>bandit</td><td>Unavailable</td>" in html
    assert "HTML report unavailable" in html


def test_findings_and_failed_pipeline_still_publish_detailed_report(report_tree):
    environment, reports, static, zap = report_tree
    (static / "bandit.sarif").write_text(json.dumps({"runs": [{"results": [{"ruleId": "B101"}]}]}))
    (static / "bandit.exit").write_text("1")
    (static / "static.exit").write_text("1")
    (static / "static.html").write_text("native findings")
    (zap / "anonymous.html").write_text("partial scan")
    (zap / "exit-code.txt").write_text("3")
    (zap / "http-junit.xml").write_text(
        "<testsuite><testcase><failure>bad TLS</failure></testcase></testsuite>"
    )
    build_security(environment, reports)
    html = (reports / "security/index.html").read_text()
    assert "<td>bandit</td><td>Failed</td><td>1</td>" in html
    assert "<strong>Failed</strong>" in html
    assert 'href="static.html"' in html
    assert 'href="zap/anonymous.html"' in html
    assert 'href="zap/admin.html"' not in html
    assert "0 passed, 1 failed" in html


def test_skipped_zap_is_explicit_and_does_not_publish_stale_scans(report_tree, monkeypatch):
    environment, reports, _, zap = report_tree
    monkeypatch.setenv("SECURITY_ZAP_SELECTED", "false")
    (zap / "admin.html").write_text("old scan")
    build_security(environment, reports)
    html = (reports / "security/index.html").read_text()
    assert "<strong>Skipped</strong>" in html
    assert not (reports / "security/zap/admin.html").exists()
    markdown = (reports / "security/comment.md").read_text()
    for role in ("anonymous", "student", "admin"):
        assert [role, "Skipped", "—", "—", "—", "—", "—", "Unavailable"] in comment_rows(markdown)


def test_sarif_counts_result_levels_rule_defaults_and_unknown_levels(report_tree):
    environment, reports, static, _ = report_tree
    run = {
        "tool": {
            "driver": {
                "rules": [
                    {"id": "default-error", "defaultConfiguration": {"level": "error"}},
                    {"id": "default-note", "defaultConfiguration": {"level": "note"}},
                ]
            }
        },
        "results": [
            {"level": "error"},
            {"ruleId": "default-error"},
            {"ruleIndex": 1},
            {"ruleId": "default-error", "level": "warning"},
            {},  # SARIF's default when neither result nor rule sets a level.
            {"level": "none"},
            {"level": "new-level"},
        ],
    }
    (static / "semgrep.sarif").write_text(
        json.dumps({"runs": [run, {"results": [{"level": "note"}]}]})
    )
    (static / "semgrep.exit").write_text("1")
    (static / "static.html").write_text("shared report")
    row = scanner(static, "semgrep")
    assert row["findings"] == 8
    assert row["severities"] == {"error": 2, "warning": 2, "note": 2, "none": 1, "unknown": 1}
    build_security(environment, reports)
    assert ["Semgrep", "Failed", "2", "2", "2", "1", "1", "HTML"] in comment_rows(
        (reports / "security/comment.md").read_text()
    )


def test_sarif_execution_error_is_not_a_clean_scan(report_tree):
    _, _, static, _ = report_tree
    (static / "bandit.sarif").write_text(
        json.dumps(
            {
                "runs": [
                    {
                        "results": [],
                        "invocations": [{"executionSuccessful": False}],
                    }
                ]
            }
        )
    )
    (static / "bandit.exit").write_text("0")
    assert scanner(static, "bandit")["status"] == "Error"


@pytest.mark.parametrize(
    "code,outcome", [(0, "Passed"), (1, "Failed"), (2, "Warning"), (3, "Error"), (125, "Error")]
)
def test_zap_counts_alert_groups_and_uses_each_scan_exit_code(report_tree, code, outcome):
    environment, reports, _, zap = report_tree
    alerts = [
        {"riskcode": risk, "count": "100", "instances": [{}] * 100} for risk in (3, 2, 1, 0, 9)
    ]
    (zap / "student.json").write_text(json.dumps({"site": [{"alerts": alerts}]}))
    (zap / "student.exit").write_text(str(code))
    (zap / "student.html").write_text("ZAP report")
    # An overall stand failure must not overwrite this identity's actual outcome.
    (zap / "exit-code.txt").write_text("1")
    row = zap_scan(zap, "student", skipped=False)
    assert row["status"] == outcome
    assert row["severities"] == {"high": 1, "medium": 1, "low": 1, "informational": 1, "unknown": 1}
    build_security(environment, reports)
    markdown = (reports / "security/comment.md").read_text()
    assert ["student", outcome, "1", "1", "1", "1", "1", "HTML"] in comment_rows(markdown)
    assert ["anonymous", "Unavailable", "—", "—", "—", "—", "—", "Unavailable"] in comment_rows(
        markdown
    )


@pytest.mark.parametrize(
    "report", [None, "not JSON", '{"site": []}', '{"site": [{"alerts": null}]}']
)
def test_missing_zap_data_does_not_become_zero_findings(report_tree, report):
    _, _, _, zap = report_tree
    (zap / "admin.exit").write_text("0")
    if report is not None:
        (zap / "admin.json").write_text(report)
    row = zap_scan(zap, "admin", skipped=False)
    assert row["status"] == "Unavailable"
    assert row["severities"] is None


def test_workflow_resolves_report_links_against_deployed_url(report_tree, tmp_path):
    environment, reports, static, zap = report_tree
    (static / "static.html").write_text("native HTML")
    (zap / "admin.html").write_text("native HTML")
    build_security(environment, reports)
    incoming = tmp_path / "incoming/security"
    incoming.mkdir(parents=True)
    (incoming / "comment.md").write_text((reports / "security/comment.md").read_text())
    workflow = yaml.safe_load(
        (Path(__file__).resolve().parents[2] / ".github/workflows/pull-request.yml").read_text()
    )
    command = next(
        step["run"]
        for step in workflow["jobs"]["summary"]["steps"]
        if step.get("id") == "security-comment"
    )
    base = "https://reports.example/course/pr-preview/pr-29/security/"
    subprocess.run(
        ["bash", "-euo", "pipefail", "-c", command],
        cwd=tmp_path,
        env={**os.environ, "REPORT_BASE_URL": base},
        check=True,
    )
    comment = (tmp_path / "security-comment.md").read_text()
    assert comment.count(f'href="{base}static.html"') == 2
    assert f'href="{base}zap/admin.html"' in comment
    assert 'href="static.html"' not in comment
