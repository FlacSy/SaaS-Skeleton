"""TDD: unit-тесты billing эндпоинтов (с dependency override)."""

import pytest
from unittest.mock import AsyncMock, MagicMock


@pytest.fixture
def mock_user():
    """Фейковый пользователь с tenant_id."""
    user = MagicMock()
    user.id = 1
    user.email = "user@example.com"
    user.tenant_id = 10
    user.role.value = "user"
    return user


@pytest.fixture
def client(mock_user):
    from fastapi.testclient import TestClient
    from main import app
    from app.auth.core.deps import get_current_user
    from app.billing.dependencies import get_billing_service
    from app.billing.models.billing_model import TrialStatusResponse

    mock_billing = AsyncMock()
    mock_billing.get_subscription = AsyncMock(return_value=None)
    mock_billing.get_trial_status = AsyncMock(
        return_value=TrialStatusResponse(in_trial=False, trial_ends_at=None, days_remaining=None)
    )
    mock_billing.create_subscription = AsyncMock(side_effect=ValueError("Mock error"))
    mock_billing.start_trial = AsyncMock(side_effect=ValueError("Mock error"))
    mock_billing._subscription_to_response = MagicMock(
        return_value=None
    )  # sync, переопределяется в тестах

    async def override_get_current_user():
        return mock_user

    def override_get_billing_service():
        return mock_billing

    app.dependency_overrides[get_current_user] = override_get_current_user
    app.dependency_overrides[get_billing_service] = override_get_billing_service

    with TestClient(app) as c:
        c._mock_billing = mock_billing
        c._mock_user = mock_user
        yield c

    app.dependency_overrides.pop(get_current_user, None)
    app.dependency_overrides.pop(get_billing_service, None)


def test_get_subscription_requires_auth():
    """GET /billing/subscription без токена — 401."""
    from fastapi.testclient import TestClient
    from main import app

    with TestClient(app) as client:
        resp = client.get("/api/v1/billing/subscription")
    assert resp.status_code == 401


def test_get_subscription_returns_none_when_no_sub(client):
    """GET /subscription — None когда подписки нет."""
    client._mock_billing.get_subscription.return_value = None

    resp = client.get(
        "/api/v1/billing/subscription",
        headers={"Authorization": "Bearer fake-token"},
    )
    assert resp.status_code == 200
    assert resp.json() is None


def test_get_subscription_returns_subscription(client):
    """GET /subscription — возвращает подписку."""
    from app.billing.models.billing_model import SubscriptionResponse

    sub = MagicMock()
    resp_model = SubscriptionResponse(
        id=1,
        tenant_id=10,
        plan="pro",
        status="active",
        trial_ends_at=None,
        current_period_end=None,
    )
    client._mock_billing.get_subscription.return_value = sub
    client._mock_billing._subscription_to_response.return_value = resp_model  # sync Mock

    resp = client.get("/api/v1/billing/subscription")
    assert resp.status_code == 200
    data = resp.json()
    assert data["plan"] == "pro"
    assert data["status"] == "active"


def test_get_trial_status(client):
    """GET /trial — возвращает статус trial."""
    resp = client.get(
        "/api/v1/billing/trial",
        headers={"Authorization": "Bearer x"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "in_trial" in data
    assert data["in_trial"] is False


def test_start_trial_success(client):
    """POST /trial/start — успешный запуск trial."""
    from datetime import datetime
    from app.billing.models.billing_model import StartTrialResponse

    client._mock_billing.start_trial = AsyncMock(
        return_value=StartTrialResponse(
            success=True,
            trial_ends_at=datetime(2026, 3, 1),
            message="Trial на 14 дней активирован",
        )
    )

    resp = client.post(
        "/api/v1/billing/trial/start",
        headers={"Authorization": "Bearer x"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["success"] is True
    assert "trial_ends_at" in data


def test_create_subscription_requires_auth():
    """POST /subscription без токена — 401."""
    from fastapi.testclient import TestClient
    from main import app

    with TestClient(app) as client:
        resp = client.post(
            "/api/v1/billing/subscription",
            json={"plan": "pro"},
        )
    assert resp.status_code == 401
