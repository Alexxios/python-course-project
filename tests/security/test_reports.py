"""Public reports must distinguish missing/failed scans and exclude private artifacts."""

import json
from pathlib import Path

import pytest
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from scripts.security_reports import build_security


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
