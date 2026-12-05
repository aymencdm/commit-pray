"""Shared pytest fixtures. Uses a fresh temporary SQLite database per test."""

import os
import uuid

import pytest
from fastapi.testclient import TestClient

os.environ.setdefault("ENV", "test")
os.environ.setdefault("RATE_LIMIT_ENABLED", "false")
os.environ.setdefault("JWT_SECRET", "test-secret")
os.environ.setdefault("BCRYPT_ROUNDS", "4")

from app.config import get_settings  # noqa: E402
from app.security import rate_limiter  # noqa: E402


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'test.db'}")
    monkeypatch.setenv("ENV", "test")
    monkeypatch.setenv("RATE_LIMIT_ENABLED", "false")
    monkeypatch.setenv("JWT_SECRET", "test-secret")
    monkeypatch.setenv("BCRYPT_ROUNDS", "4")
    get_settings.cache_clear()
    rate_limiter.reset()

    from app.main import create_app

    app = create_app()
    with TestClient(app) as test_client:
        yield test_client

    rate_limiter.reset()
    get_settings.cache_clear()


@pytest.fixture()
def signup(client):
    def _signup(
        email: str | None = None,
        password: str = "password123",
        name: str = "Test User",
        major: str = "Computer Science",
        username: str | None = None,
    ) -> dict:
        email = email or f"user-{uuid.uuid4().hex[:10]}@example.com"
        username = username or f"user_{uuid.uuid4().hex[:10]}"
        response = client.post(
            "/api/auth/signup",
            json={
                "email": email,
                "username": username,
                "password": password,
                "name": name,
                "major": major,
            },
        )
        assert response.status_code == 201, response.text
        return response.json()

    return _signup


@pytest.fixture()
def auth(signup):
    data = signup()
    headers = {"Authorization": f"Bearer {data['access_token']}"}
    return headers, data["user"], data["access_token"]


@pytest.fixture()
def seeded(client):
    from app.seed import seed_database

    result = seed_database(
        client.app.state.engine,
        client.app.state.SessionLocal,
        reset=True,
        settings=client.app.state.settings,
    )
    assert result["seeded"] is True
    return client


@pytest.fixture()
def login_as(client):
    def _login(email: str, password: str = "demo1234"):
        response = client.post(
            "/api/auth/login", json={"email": email, "password": password}
        )
        assert response.status_code == 200, response.text
        body = response.json()
        return {"Authorization": f"Bearer {body['access_token']}"}, body["user"]

    return _login
