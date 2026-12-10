"""Probe the real nginx edge, TLS handshake and forwarded-header handling."""

import os
import socket
import ssl
from urllib.parse import urlsplit

import pytest


@pytest.mark.parametrize("version", [ssl.TLSVersion.TLSv1_2, ssl.TLSVersion.TLSv1_3])
def test_modern_tls_is_accepted(version):
    target = urlsplit(os.environ["SECURITY_BASE_URL"])
    context = ssl.create_default_context(cafile=os.environ["SECURITY_CA"])
    context.minimum_version = context.maximum_version = version
    with (
        socket.create_connection((target.hostname, target.port or 443), timeout=5) as connection,
        context.wrap_socket(connection, server_hostname=target.hostname) as secured,
    ):
        assert secured.version() in {"TLSv1.2", "TLSv1.3"}


@pytest.mark.parametrize("version", [ssl.TLSVersion.TLSv1, ssl.TLSVersion.TLSv1_1])
def test_legacy_tls_is_rejected(version):
    target = urlsplit(os.environ["SECURITY_BASE_URL"])
    context = ssl.create_default_context(cafile=os.environ["SECURITY_CA"])
    context.minimum_version = context.maximum_version = version
    context.set_ciphers("ALL:@SECLEVEL=0")
    with (
        socket.create_connection((target.hostname, target.port or 443), timeout=5) as connection,
        pytest.raises(ssl.SSLError),
        context.wrap_socket(connection, server_hostname=target.hostname),
    ):
        pass


@pytest.mark.parametrize("path", ["/api/v1/me", "/not-found"])
def test_security_headers_cover_api_and_edge_errors(client, path):
    response = client.get(path)
    assert response.headers["strict-transport-security"] == "max-age=31536000"
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    assert response.headers["referrer-policy"] == "no-referrer"
    assert "default-src 'none'" in response.headers["content-security-policy"]
    assert "camera=()" in response.headers["permissions-policy"]
    assert response.headers["cache-control"] == "no-store"
    assert "/" not in response.headers.get("server", "")


@pytest.mark.parametrize(
    "path", ["health/live", "health/ready", "openapi.json", "docs", "docs/oauth2-redirect", "redoc"]
)
def test_internal_endpoints_are_not_public(client, path):
    assert client.get(f"/api/v1/{path}").status_code == 404


def test_redirect_does_not_trust_client_host(client):
    response = client.get("http://nginx/api/v1/me", headers={"Host": "untrusted.example"})
    assert response.status_code == 308
    assert response.headers["location"] == "https://nginx:443/api/v1/me"


def test_forwarded_headers_are_replaced_by_nginx(client):
    response = client.get(
        "/api/v1/me/", headers={"X-Forwarded-Proto": "http", "X-Forwarded-For": "203.0.113.1"}
    )
    assert response.status_code == 307
    assert response.headers["location"] == "https://nginx/api/v1/me"


def test_oversized_request_is_rejected_at_edge(client):
    response = client.post("/api/v1/auth/login", content=b"x" * (1024 * 1024 + 1))
    assert response.status_code == 413
    assert response.headers["content-type"].startswith("application/json")
    assert response.headers["x-content-type-options"] == "nosniff"
