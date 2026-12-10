"""Check real-path filtering, which Semgrep's native rule tests do not exercise."""

import json
import os
from pathlib import Path

import pytest

pytestmark = pytest.mark.skipif(
    not os.environ.get("SEMGREP_PATH_REPORT"),
    reason="Run with just security-static to produce a fresh Semgrep fixture report",
)


def test_token_rule_is_limited_to_security_files():
    report = json.loads(Path(os.environ["SEMGREP_PATH_REPORT"]).read_text())
    assert not report["errors"], report["errors"]
    assert all(hit["path"].endswith("/auth.py") for hit in report["results"])
    randomness = [
        hit for hit in report["results"] if hit["check_id"].endswith("no-insecure-token-randomness")
    ]
    assert len(randomness) == 2, randomness
