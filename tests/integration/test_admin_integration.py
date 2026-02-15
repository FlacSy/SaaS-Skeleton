"""Интеграционные тесты admin с реальной БД."""

import pytest


@pytest.mark.asyncio
async def test_admin_stats_requires_auth(client):
    """GET /admin/stats без токена — 401."""
    resp = await client.get("/api/v1/admin/stats")
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_admin_stats_requires_admin_role(seed_user, client, user_auth_headers):
    """Обычный user не может вызвать /admin/stats — 403."""
    resp = await client.get("/api/v1/admin/stats", headers=user_auth_headers)
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_admin_stats_success(seed_admin, seed_user, client, auth_headers):
    """Admin получает stats."""
    resp = await client.get("/api/v1/admin/stats", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "tenants" in data
    assert "users" in data
    assert data["tenants"] >= 1
    assert data["users"] >= 2


@pytest.mark.asyncio
async def test_admin_list_tenants(seed_admin, client, auth_headers):
    """Admin получает список tenants."""
    resp = await client.get("/api/v1/admin/tenants", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert "slug" in data[0]
    assert "name" in data[0]


@pytest.mark.asyncio
async def test_admin_create_tenant(seed_admin, client, auth_headers):
    """Admin создаёт tenant."""
    resp = await client.post(
        "/api/v1/admin/tenants",
        headers=auth_headers,
        json={"name": "New Tenant", "slug": "new-tenant"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["name"] == "New Tenant"
    assert data["slug"] == "new-tenant"
    assert "id" in data


@pytest.mark.asyncio
async def test_admin_create_tenant_duplicate_slug(seed_admin, seed_tenant, client, auth_headers):
    """Создание tenant с существующим slug — 400."""
    resp = await client.post(
        "/api/v1/admin/tenants",
        headers=auth_headers,
        json={"name": "Duplicate", "slug": "test-tenant"},
    )
    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_admin_list_users(seed_admin, seed_user, client, auth_headers):
    """Admin получает список users."""
    resp = await client.get("/api/v1/admin/users", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) >= 2
    emails = [u["email"] for u in data]
    assert "admin@example.com" in emails
    assert "user@example.com" in emails


@pytest.mark.asyncio
async def test_admin_create_user(seed_admin, seed_tenant, client, auth_headers):
    """Admin создаёт user."""
    resp = await client.post(
        "/api/v1/admin/users",
        headers=auth_headers,
        json={
            "email": "newuser@example.com",
            "password": "newpass123",
            "tenant_id": seed_tenant.id,
            "role": "user",
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["email"] == "newuser@example.com"
    assert data["tenant_id"] == seed_tenant.id


@pytest.mark.asyncio
async def test_admin_create_user_login_works(seed_admin, seed_tenant, client, auth_headers):
    """Созданный admin-ом user может логиниться."""
    await client.post(
        "/api/v1/admin/users",
        headers=auth_headers,
        json={
            "email": "created@example.com",
            "password": "created123",
            "tenant_id": seed_tenant.id,
            "role": "user",
        },
    )

    resp = await client.post(
        "/api/v1/auth/login",
        json={"email": "created@example.com", "password": "created123"},
    )
    assert resp.status_code == 200
    assert "access_token" in resp.json()
