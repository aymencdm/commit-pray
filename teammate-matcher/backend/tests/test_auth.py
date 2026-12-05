from fastapi.testclient import TestClient

from app.config import get_settings
from app.security import rate_limiter


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_signup_returns_token_and_user(client):
    response = client.post(
        "/api/auth/signup",
        json={
            "email": "New.Student@Example.COM",
            "username": "New.Student",
            "password": "password123",
            "name": "New Student",
            "major": "Data Science",
        },
    )
    assert response.status_code == 201
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]
    assert body["user"]["email"] == "new.student@example.com"
    assert body["user"]["username"] == "new.student"
    assert body["user"]["is_guest"] is False
    assert "password_hash" not in body["user"]
    assert "password" not in body["user"]


def test_signup_duplicate_email_returns_409(client):
    first = {"email": "dupe@example.com", "username": "dupe_one", "password": "password123", "name": "Dupe"}
    second = {"email": "dupe@example.com", "username": "dupe_two", "password": "password123", "name": "Dupe"}
    assert client.post("/api/auth/signup", json=first).status_code == 201
    response = client.post("/api/auth/signup", json=second)
    assert response.status_code == 409


def test_signup_duplicate_username_returns_409(client):
    first = {"email": "one@example.com", "username": "same_name", "password": "password123", "name": "One"}
    second = {"email": "two@example.com", "username": "SAME_NAME", "password": "password123", "name": "Two"}
    assert client.post("/api/auth/signup", json=first).status_code == 201
    assert client.post("/api/auth/signup", json=second).status_code == 409


def test_signup_rejects_short_password(client):
    response = client.post(
        "/api/auth/signup",
        json={"email": "short@example.com", "username": "short", "password": "short", "name": "Short"},
    )
    assert response.status_code == 422


def test_signup_rejects_extra_fields(client):
    response = client.post(
        "/api/auth/signup",
        json={
            "email": "extra@example.com",
            "username": "extra",
            "password": "password123",
            "name": "Extra",
            "is_guest": True,
            "is_admin": True,
        },
    )
    assert response.status_code == 422


def test_login_success(client, signup):
    data = signup(email="login@example.com", password="password123")
    response = client.post(
        "/api/auth/login",
        json={"identifier": "LOGIN@example.com", "password": "password123"},
    )
    assert response.status_code == 200
    assert response.json()["user"]["id"] == data["user"]["id"]


def test_login_with_username(client, signup):
    data = signup(email="username-login@example.com", password="password123")
    response = client.post(
        "/api/auth/login",
        json={"identifier": data["user"]["username"], "password": "password123"},
    )
    assert response.status_code == 200
    assert response.json()["user"]["id"] == data["user"]["id"]


def test_login_wrong_password_is_generic(client, signup):
    signup(email="wrong@example.com", password="password123")
    response = client.post(
        "/api/auth/login",
        json={"identifier": "wrong@example.com", "password": "not-the-password"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email, username, or password"


def test_login_unknown_email_is_generic(client):
    response = client.post(
        "/api/auth/login",
        json={"identifier": "nobody@example.com", "password": "password123"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email, username, or password"


def test_guest_login_creates_demo_user(client):
    response = client.post("/api/auth/guest")
    assert response.status_code == 200
    body = response.json()
    assert body["user"]["email"] == "demo@otc.dev"
    assert body["user"]["username"] == "demo"
    assert body["user"]["is_guest"] is True

    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {body['access_token']}"})
    assert me.status_code == 200
    assert me.json()["email"] == "demo@otc.dev"


def test_me_requires_auth(client):
    assert client.get("/api/auth/me").status_code == 401
    assert client.get("/api/auth/me", headers={"Authorization": "Bearer garbage"}).status_code == 401


def test_rate_limit_blocks_after_ten_attempts(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'rate.db'}")
    monkeypatch.setenv("ENV", "test")
    monkeypatch.setenv("RATE_LIMIT_ENABLED", "true")
    monkeypatch.setenv("RATE_LIMIT_PER_MINUTE", "10")
    monkeypatch.setenv("JWT_SECRET", "test-secret")
    monkeypatch.setenv("BCRYPT_ROUNDS", "4")
    get_settings.cache_clear()
    rate_limiter.reset()

    from app.main import create_app

    app = create_app()
    with TestClient(app) as test_client:
        for _ in range(10):
            assert test_client.post("/api/auth/guest").status_code == 200
        assert test_client.post("/api/auth/guest").status_code == 429

    rate_limiter.reset()
    get_settings.cache_clear()
