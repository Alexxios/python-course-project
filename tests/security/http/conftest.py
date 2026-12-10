"""Connect to the already-running test stand; never construct or import the app."""

import secrets

import pytest
from client import bearer, login, open_client, read_accounts, seed_course


@pytest.fixture(scope="session")
def client():
    with open_client() as connection:
        yield connection


@pytest.fixture(scope="session")
def role_headers(client):
    return {role: bearer(login(client, account)) for role, account in read_accounts().items()}


@pytest.fixture(scope="session")
def course(client, role_headers):
    return seed_course(client, role_headers["admin"])


@pytest.fixture
def account(client):
    credentials = {
        "username": "test_" + secrets.token_hex(8),
        "password": secrets.token_urlsafe(32),
    }
    response = client.post(
        "/api/v1/auth/register",
        json={**credentials, "first_name": "Security", "last_name": "Test"},
    )
    assert response.status_code == 201
    assert response.json()["role"] == "student"
    return credentials
