import logging

from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


def test_operation_labels_and_logs_exclude_raw_paths_and_successful_probes(caplog):
    app = create_app(settings=Settings(metrics_port=9101, rate_limit_enabled=False))
    client = TestClient(app)
    caplog.set_level(logging.INFO, logger="uvicorn.error")
    for course_id in (51, 72):
        assert client.get(f"/api/v1/courses/{course_id}?search=private-value").status_code == 401
    assert client.get("/private-path").status_code == 404
    assert client.get("/api/v1/health/live").status_code == 200

    registry = app.state.telemetry.registry
    labels = {"method": "GET", "operation": "course_detail", "status": "401"}
    assert registry.get_sample_value("learning_http_requests_total", labels) == 2
    assert (
        registry.get_sample_value(
            "learning_http_request_duration_seconds_count", {"operation": "course_detail"}
        )
        == 2
    )
    assert (
        registry.get_sample_value(
            "learning_http_request_duration_seconds_count", {"operation": "liveness"}
        )
        is None
    )
    messages = [message for name, _, message in caplog.record_tuples if name == "uvicorn.error"]
    assert len(messages) == 3
    assert all("private" not in message for message in messages)
    assert "unmatched" in messages[-1]


def test_unhandled_exception_is_counted_as_a_server_error():
    app = create_app(settings=Settings(metrics_port=9101))

    @app.get("/broken")
    async def broken():
        raise RuntimeError("internal detail")

    client = TestClient(app, raise_server_exceptions=False)
    assert client.get("/broken").status_code == 500
    assert (
        app.state.telemetry.registry.get_sample_value(
            "learning_http_requests_total",
            {"method": "GET", "operation": "broken", "status": "500"},
        )
        == 1
    )
