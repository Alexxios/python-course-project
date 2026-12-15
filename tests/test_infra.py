"""Validate Compose configurations and security boundaries without starting containers."""

import ipaddress
import json
import os
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
COMBINATIONS = {
    "base": ["docker-compose.yml"],
    "dev": ["docker-compose.yml", "docker-compose.dev.yml"],
    "orbstack": ["docker-compose.yml", "docker-compose.dev.yml", "docker-compose.orbstack.yml"],
    "https": ["docker-compose.yml", "docker-compose.dev.yml", "docker-compose.https.yml"],
    "security": ["docker-compose.security.yml"],
}


@pytest.mark.parametrize("name", COMBINATIONS)
@pytest.mark.parametrize("custom_network", [False, True], ids=["defaults", "custom-network"])
def test_compose_configuration(name, custom_network, tmp_path):
    environment = {
        **os.environ,
        "DAST_MOUNT_DIR": str(tmp_path),
        "DAST_CERT_DIR": str(tmp_path),
    }
    if custom_network:
        environment.update(
            TLS_PROXY_SUBNET="172.29.90.0/24",
            TLS_PROXY_IP="172.29.90.10",
            DAST_SUBNET="172.29.91.0/24",
            DAST_PROXY_IP="172.29.91.10",
        )
    args = ["docker", "compose", "--env-file", ".env.example", "-p", "infra-check"]
    for file in COMBINATIONS[name]:
        args.extend(["-f", f"infra/{file}"])
    result = subprocess.run(
        [*args, "config", "--format", "json"],
        cwd=ROOT,
        env=environment,
        check=True,
        capture_output=True,
        text=True,
    )
    config = json.loads(result.stdout)
    services = config["services"]
    networks = config["networks"]
    for service in services.values():
        if service.get("ports"):
            assert any(not networks[network].get("internal") for network in service["networks"]), (
                "Published ports require a non-internal network"
            )
    if name != "base":
        assert (
            services["api"]["depends_on"]["migrate"]["condition"]
            == "service_completed_successfully"
        )
    if name in {"https", "security"}:
        assert not services["api"].get("ports"), "API port must stay private"
        proxy_network = "tls-proxy" if name == "https" else "default"
        proxy_ip = services["nginx"]["networks"][proxy_network]["ipv4_address"]
        assert services["api"]["environment"]["FORWARDED_ALLOW_IPS"] == proxy_ip
        assert ipaddress.ip_address(proxy_ip) in ipaddress.ip_network(
            networks[proxy_network]["ipam"]["config"][0]["subnet"]
        )
        assert services["nginx"]["depends_on"]["api"]["condition"] == "service_healthy"
    if name == "security":
        assert all(not service.get("ports") for service in services.values())
        assert all(network.get("internal") for network in networks.values())
        assert services["checks"]["image"] != services["api"]["image"]
        assert "DATABASE_URL" not in services["checks"]["environment"]
        assert "DATABASE_URL" not in services["prepare"]["environment"]
