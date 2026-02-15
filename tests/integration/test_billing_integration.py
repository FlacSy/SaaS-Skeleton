"""Интеграционные тесты billing с реальной БД."""

import pytest


@pytest.mark.asyncio
async def test_get_subscription_requires_auth(client):
    """GET /billing/subscription без токена — 401."""
    resp = await client.get("/api/v1/billing/subscription")
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_get_subscription_returns_none_when_no_sub(seed_user, client, user_auth_headers):
    """GET /subscription — None когда подписки нет."""
    resp = await client.get(
        "/api/v1/billing/subscription",
        headers=user_auth_headers,
    )
    assert resp.status_code == 200
    assert resp.json() is None


@pytest.mark.asyncio
async def test_get_trial_status(seed_user, client, user_auth_headers):
    """GET /trial — возвращает статус trial."""
    resp = await client.get(
        "/api/v1/billing/trial",
        headers=user_auth_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "in_trial" in data
    assert data["in_trial"] is False


@pytest.mark.asyncio
async def test_start_trial_success(seed_user, client, user_auth_headers):
    """POST /trial/start — успешный запуск trial."""
    resp = await client.post(
        "/api/v1/billing/trial/start",
        headers=user_auth_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["success"] is True
    assert "trial_ends_at" in data


@pytest.mark.asyncio
async def test_start_trial_then_get_trial_status(seed_user, client, user_auth_headers):
    """После start trial — GET /trial возвращает in_trial=True."""
    r1 = await client.post(
        "/api/v1/billing/trial/start",
        headers=user_auth_headers,
    )
    assert r1.status_code == 200

    r2 = await client.get("/api/v1/billing/trial", headers=user_auth_headers)
    assert r2.status_code == 200
    assert r2.json()["in_trial"] is True
    assert r2.json()["days_remaining"] is not None


@pytest.mark.asyncio
async def test_create_subscription_requires_auth(client):
    """POST /subscription без токена — 401."""
    resp = await client.post(
        "/api/v1/billing/subscription",
        json={"plan": "pro"},
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_create_subscription_success(seed_user, client, user_auth_headers):
    """POST /subscription — создаёт подписку (mock provider)."""
    resp = await client.post(
        "/api/v1/billing/subscription",
        headers=user_auth_headers,
        json={"plan": "pro"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["plan"] in ("pro", "Pro")
    assert "status" in data


@pytest.mark.asyncio
async def test_billing_tenant_isolation(seed_tenant, seed_user, client, test_async_session_fixture):
    """Данные billing привязаны к tenant пользователя (multi-tenant)."""
    from core.schemas import Tenant, User
    from core.schemas.user_schema import UserRole
    from core.utils.password import hash_password

    # Второй tenant и user в отдельной сессии (избегаем конфликта с client)
    async with test_async_session_fixture() as sess:
        tenant2 = Tenant(name="Other Tenant", slug="other")
        sess.add(tenant2)
        await sess.commit()
        await sess.refresh(tenant2)

        user2 = User(
            email="other@example.com",
            hashed_password=hash_password("pass2"),
            tenant_id=tenant2.id,
            role=UserRole.USER,
        )
        sess.add(user2)
        await sess.commit()

    # Логин user1
    r1 = await client.post(
        "/api/v1/auth/login",
        json={"email": "user@example.com", "password": "user123"},
    )
    token1 = r1.json()["access_token"]

    # User1 стартует trial
    r2 = await client.post(
        "/api/v1/billing/trial/start",
        headers={"Authorization": f"Bearer {token1}"},
    )
    assert r2.status_code == 200

    # User2 не видит подписку user1
    r3 = await client.post(
        "/api/v1/auth/login",
        json={"email": "other@example.com", "password": "pass2"},
    )
    assert r3.status_code == 200, r3.text
    token2 = r3.json()["access_token"]

    r4 = await client.get(
        "/api/v1/billing/subscription",
        headers={"Authorization": f"Bearer {token2}"},
    )
    assert r4.status_code == 200
    # User2 не начинал trial — подписки нет или своя
    assert r4.json() is None or r4.json().get("tenant_id") == tenant2.id
