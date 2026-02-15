"""Unit-тесты: права доступа и multi-tenant изоляция."""

from unittest.mock import AsyncMock, MagicMock

import pytest
from fastapi.testclient import TestClient

from app.admin.dependencies import get_admin_service
from app.auth.core.deps import get_current_user, require_role
from app.billing.dependencies import get_billing_service
from core.schemas.user_schema import UserRole
from main import app

# ----- Фикстуры пользователей -----


@pytest.fixture
def user_tenant_a():
    """Пользователь tenant 1 (роль user)."""
    u = MagicMock()
    u.id = 1
    u.email = "user-a@tenant1.com"
    u.tenant_id = 1
    u.role = UserRole.USER
    return u


@pytest.fixture
def user_tenant_b():
    """Пользователь tenant 2 (роль user)."""
    u = MagicMock()
    u.id = 2
    u.email = "user-b@tenant2.com"
    u.tenant_id = 2
    u.role = UserRole.USER
    return u


@pytest.fixture
def admin_user():
    """Admin (tenant 1)."""
    u = MagicMock()
    u.id = 99
    u.email = "admin@example.com"
    u.tenant_id = 1
    u.role = UserRole.ADMIN
    return u


# ----- Multi-tenant: Billing -----


def test_billing_uses_tenant_from_token(user_tenant_a):
    """Billing возвращает данные только своего tenant (из JWT)."""
    from app.billing.models.billing_model import SubscriptionResponse

    mock_billing = AsyncMock()
    mock_billing.get_subscription = AsyncMock(return_value=None)
    mock_billing.get_trial_status = AsyncMock(
        return_value=MagicMock(in_trial=False, trial_ends_at=None, days_remaining=None)
    )
    mock_billing._subscription_to_response = MagicMock(return_value=None)

    async def override_user():
        return user_tenant_a

    def override_billing():
        return mock_billing

    app.dependency_overrides[get_current_user] = override_user
    app.dependency_overrides[get_billing_service] = override_billing

    with TestClient(app) as client:
        resp = client.get(
            "/api/v1/billing/subscription",
            headers={"Authorization": "Bearer x"},
        )
        assert resp.status_code == 200
        # get_subscription был вызван с tenant_id=1 (из user_tenant_a)
        mock_billing.get_subscription.assert_called_once_with(1)

    app.dependency_overrides.clear()


def test_billing_tenant_b_isolated(user_tenant_b):
    """Пользователь tenant 2 получает данные tenant 2, не tenant 1."""
    mock_billing = AsyncMock()
    mock_billing.get_subscription = AsyncMock(return_value=None)
    mock_billing.get_trial_status = AsyncMock(
        return_value=MagicMock(in_trial=False, trial_ends_at=None, days_remaining=None)
    )
    mock_billing._subscription_to_response = MagicMock(return_value=None)

    async def override_user():
        return user_tenant_b

    app.dependency_overrides[get_current_user] = override_user
    app.dependency_overrides[get_billing_service] = lambda: mock_billing

    with TestClient(app) as client:
        client.get(
            "/api/v1/billing/subscription",
            headers={"Authorization": "Bearer x"},
        )
        mock_billing.get_subscription.assert_called_once_with(2)

    app.dependency_overrides.clear()


# ----- Роли: Admin vs User -----


def test_admin_endpoints_require_admin_role(user_tenant_a):
    """Обычный user не может вызвать admin эндпоинты."""
    mock_admin = AsyncMock()
    mock_admin.list_tenants = AsyncMock(return_value=[])

    async def override_user():
        return user_tenant_a

    app.dependency_overrides[get_current_user] = override_user
    app.dependency_overrides[get_admin_service] = lambda: mock_admin

    with TestClient(app) as client:
        resp = client.get(
            "/api/v1/admin/tenants",
            headers={"Authorization": "Bearer x"},
        )
        assert resp.status_code == 403
        mock_admin.list_tenants.assert_not_called()

    app.dependency_overrides.clear()


def test_admin_can_access_admin_endpoints(admin_user):
    """Admin может вызвать admin эндпоинты."""
    mock_repo = AsyncMock()
    mock_repo.count_tenants = AsyncMock(return_value=5)
    mock_repo.count_users = AsyncMock(return_value=10)

    mock_admin = MagicMock()
    mock_admin.admin_repo = mock_repo

    async def override_user():
        return admin_user

    app.dependency_overrides[get_current_user] = override_user
    app.dependency_overrides[get_admin_service] = lambda: mock_admin

    with TestClient(app) as client:
        resp = client.get(
            "/api/v1/admin/stats",
            headers={"Authorization": "Bearer x"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["tenants"] == 5
        assert data["users"] == 10

    app.dependency_overrides.clear()


def test_admin_users_without_auth():
    """Admin эндпоинты без токена — 401."""
    with TestClient(app) as client:
        resp = client.get("/api/v1/admin/tenants")
    assert resp.status_code == 401


def test_users_me_requires_auth():
    """GET /users/me без токена — 401."""
    with TestClient(app) as client:
        resp = client.get("/api/v1/users/me")
    assert resp.status_code == 401
