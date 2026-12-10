"""Run the packaged ZAP API scanner against only the disposable nginx service."""

import json
import os
import subprocess
import sys
from pathlib import Path

role = sys.argv[1]
if role not in {"anonymous", "student", "admin"}:
    raise SystemExit("Choose anonymous, student, or admin")
environment = os.environ.copy()
environment["PYTHONUNBUFFERED"] = "1"
if role != "anonymous":
    tokens = json.loads(Path("/zap/wrk/tokens.json").read_text())
    environment["ZAP_AUTH_HEADER_VALUE"] = f"Bearer {tokens[role]}"
    environment["ZAP_AUTH_HEADER_SITE"] = "nginx"
result = subprocess.run(
    [
        "zap-api-scan.py",
        "-t",
        f"/zap/wrk/{role}-openapi.json",
        "-f",
        "openapi",
        "-c",
        "/tests/security/zap/rules.tsv",
        "-r",
        f"{role}.html",
        "-J",
        f"{role}.json",
        "-w",
        f"{role}.md",
        "-T",
        "5",
        "-z",
        "-silent -config connection.timeoutInSecs=10 -config ascan.maxScanDurationInMins=10 -config ascan.maxRuleDurationInMins=2",
    ],
    env=environment,
    check=False,
    timeout=1200,
)
# Codes 1 (FAIL), 2 (WARN), and 3 (scanner error) all fail the job.
raise SystemExit(result.returncode)
