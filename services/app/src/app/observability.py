"""HTTP metrics and structured operation logs for the learning API."""

import logging
from collections.abc import Iterator
from contextlib import ExitStack, contextmanager
from time import perf_counter, time_ns

from opentelemetry.exporter.otlp.proto.http.log_exporter import OTLPLogExporter
from opentelemetry.logs import Logger, SeverityNumber
from opentelemetry.sdk.logs import LoggerProvider
from opentelemetry.sdk.logs.export import BatchLogRecordProcessor
from opentelemetry.sdk.resources import Resource
from prometheus_client import CollectorRegistry, Counter, Histogram, start_http_server
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.config import Settings

access_log = logging.getLogger("uvicorn.error")
HTTP_METHODS = {"GET", "HEAD", "POST", "PUT", "DELETE", "PATCH", "OPTIONS", "TRACE", "CONNECT"}


class HttpTelemetry:
    def __init__(self) -> None:
        self.registry = CollectorRegistry()
        self.requests = Counter(
            "learning_http_requests",
            "Completed API requests",
            ("method", "operation", "status"),
            registry=self.registry,
        )
        self.duration = Histogram(
            "learning_http_request_duration_seconds",
            "API request duration in seconds",
            ("operation",),
            registry=self.registry,
        )
        self.logger: Logger | None = None

    @contextmanager
    def run(self, settings: Settings) -> Iterator[None]:
        with ExitStack() as stack:
            if settings.metrics_port is not None:
                server, thread = start_http_server(settings.metrics_port, registry=self.registry)
                stack.callback(server.server_close)
                stack.callback(thread.join)
                stack.callback(server.shutdown)
            if endpoint := settings.otel_exporter_otlp_logs_endpoint:
                provider = LoggerProvider(
                    resource=Resource({"service.name": "learning-api"}), shutdown_on_exit=False
                )
                stack.callback(provider.shutdown)
                provider.add_log_record_processor(
                    BatchLogRecordProcessor(OTLPLogExporter(endpoint=endpoint))
                )
                self.logger = provider.get_logger(__name__)
            try:
                yield
            finally:
                self.logger = None

    def record(self, scope: Scope, status: int, elapsed: float) -> None:
        # Only record server-defined operation names, including for rejected requests.
        operation = getattr(scope.get("endpoint"), "__name__", "unmatched")
        if status < 400 and operation in {"liveness", "readiness"}:
            return
        method = scope["method"] if scope["method"] in HTTP_METHODS else "OTHER"
        self.requests.labels(method, operation, str(status)).inc()
        self.duration.labels(operation).observe(elapsed)
        severity = SeverityNumber.INFO
        if status >= 500:
            severity = SeverityNumber.ERROR
        elif status >= 400:
            severity = SeverityNumber.WARN
        message = f"{method} {operation} → HTTP {status} ({elapsed * 1000:.1f} ms)"
        access_log.log(getattr(logging, severity.name), message)
        if self.logger is not None:
            self.logger.emit(
                timestamp=time_ns(),
                severity_number=severity,
                severity_text=severity.name,
                body=message,
                attributes={
                    "http.request.method": method,
                    "operation": operation,
                    "http.response.status_code": status,
                    "duration_ms": round(elapsed * 1000, 3),
                },
            )


class HttpTelemetryMiddleware:
    def __init__(self, app: ASGIApp, telemetry: HttpTelemetry) -> None:
        self.app = app
        self.telemetry = telemetry

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        start = perf_counter()
        status = None

        async def observe_send(message: Message) -> None:
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
            await send(message)

        try:
            await self.app(scope, receive, observe_send)
        except Exception:
            if status is None:
                status = 500
            raise
        finally:
            if status is not None:
                self.telemetry.record(scope, status, perf_counter() - start)
