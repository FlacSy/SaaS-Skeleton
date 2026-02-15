"""TDD: unit-тесты auth эндпоинтов (с dependency override)."""

from unittest.mock import AsyncMock

import pytest


@pytest.fixture
def client():
    from fastapi.testclient import TestClient

    from app.auth.dependencies import get_auth_service
    from main import app

    mock_svc = AsyncMock()
    mock_svc.login = AsyncMock(return_value=None)
    mock_svc.refresh_tokens = AsyncMock(return_value=None)
    mock_svc.get_user_by_id = AsyncMock(return_value=None)

    def override_get_auth_service():
        return mock_svc

    app.dependency_overrides[get_auth_service] = override_get_auth_service

    with TestClient(app) as c:
        c._mock_auth_service = mock_svc
        yield c

    app.dependency_overrides.clear()


def test_me_requires_auth(client):
    """GET /me без токена — 401."""
    resp = client.get("/api/v1/auth/me")
    assert resp.status_code == 401


def test_login_success(client):
    """Успешный вход возвращает access и refresh токены."""
    client._mock_auth_service.login.return_value = {
        "access_token": "tok",
        "refresh_token": "ref",
        "token_type": "bearer",
    }

    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "admin123"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password(client):
    """Неверный пароль — 401."""
    client._mock_auth_service.login.return_value = None

    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "wrong"},
    )
    assert resp.status_code == 401


def test_login_nonexistent_user(client):
    """Несуществующий email — 401."""
    client._mock_auth_service.login.return_value = None

    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "nobody@example.com", "password": "any"},
    )
    assert resp.status_code == 401


def test_refresh_token(client):
    """Refresh токен выдаёт новую пару токенов."""
    client._mock_auth_service.refresh_tokens.return_value = {
        "access_token": "new-tok",
        "refresh_token": "new-ref",
        "token_type": "bearer",
    }

    resp = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": "old-refresh-token"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert "refresh_token" in data


def test_refresh_invalid_token(client):
    """Невалидный refresh токен — 401."""
    client._mock_auth_service.refresh_tokens.return_value = None

    resp = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": "invalid-token-xyz"},
    )
    assert resp.status_code == 401
