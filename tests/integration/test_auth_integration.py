"""Интеграционные тесты auth: логин, refresh, /me с реальной БД."""

import pytest


@pytest.mark.asyncio
async def test_login_success(seed_admin, client):
    """Успешный вход возвращает access и refresh токены."""
    resp = await client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "admin123"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"
    assert len(data["access_token"]) > 20
    assert len(data["refresh_token"]) > 20


@pytest.mark.asyncio
async def test_login_wrong_password(seed_admin, client):
    """Неверный пароль — 401."""
    resp = await client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "wrong"},
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_login_nonexistent_user(client):
    """Несуществующий email — 401."""
    resp = await client.post(
        "/api/v1/auth/login",
        json={"email": "nobody@example.com", "password": "any"},
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_me_requires_auth(client):
    """GET /me без токена — 401."""
    resp = await client.get("/api/v1/auth/me")
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_me_returns_user(seed_admin, client, auth_headers):
    """GET /me с токеном возвращает данные пользователя."""
    resp = await client.get("/api/v1/auth/me", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["email"] == "admin@example.com"
    assert "id" in data
    assert "tenant_id" in data


@pytest.mark.asyncio
async def test_refresh_token(seed_admin, client):
    """Refresh токен выдаёт новую пару токенов."""
    login_resp = await client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "admin123"},
    )
    refresh_token = login_resp.json()["refresh_token"]

    resp = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": refresh_token},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert "refresh_token" in data
    # Refresh выдаёт новую пару (refresh всегда новый из-за ротации)
    assert data["refresh_token"] != refresh_token


@pytest.mark.asyncio
async def test_refresh_invalid_token(client):
    """Невалидный refresh токен — 401."""
    resp = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": "invalid-token-xyz"},
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_refresh_reuse_old_token_fails(seed_admin, client):
    """Повторное использование refresh токена — 401 (ротация)."""
    login_resp = await client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "admin123"},
    )
    refresh_token = login_resp.json()["refresh_token"]

    # Первое использование — OK
    r1 = await client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
    assert r1.status_code == 200

    # Второе использование того же токена — 401
    r2 = await client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
    assert r2.status_code == 401
