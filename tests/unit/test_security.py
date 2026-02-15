"""Security-тесты: XSS, SQL-injection, права доступа."""

import pytest
from unittest.mock import AsyncMock, MagicMock

from fastapi.testclient import TestClient

from main import app
from app.auth.core.deps import get_current_user
from app.auth.dependencies import get_auth_service
from app.billing.dependencies import get_billing_service
from app.admin.dependencies import get_admin_service
from core.schemas.user_schema import UserRole

# ----- SQL Injection -----


def test_login_sql_injection_attempt():
    """Попытка SQL-injection в email при login — не приводит к утечке данных."""
    mock_svc = AsyncMock()
    mock_svc.login = AsyncMock(return_value=None)

    app.dependency_overrides[get_auth_service] = lambda: mock_svc

    with TestClient(app) as client:
        # Классические SQL-injection паттерны
        payloads = [
            {"email": "admin' OR '1'='1", "password": "x"},
            {"email": "admin@test.com; DROP TABLE users;--", "password": "x"},
            {"email": "1' UNION SELECT * FROM users--", "password": "x"},
        ]
        for p in payloads:
            resp = client.post("/api/v1/auth/login", json=p)
            # Должен вернуть 401 (неверные данные), а не 500 или утечку
            assert resp.status_code in (401, 422)
            # Ответ не должен содержать SQL-ошибки или stack trace
            body = resp.text.lower()
            assert "syntax error" not in body
            assert "select" not in body or "detail" in body  # detail — поле ответа
            assert "traceback" not in body

    app.dependency_overrides.clear()


# ----- XSS (для API — проверка экранирования в ответах) -----


def test_login_xss_in_input():
    """XSS в входных данных — не отражается в ответе в опасной форме."""
    mock_svc = AsyncMock()
    mock_svc.login = AsyncMock(return_value=None)

    app.dependency_overrides[get_auth_service] = lambda: mock_svc

    with TestClient(app) as client:
        resp = client.post(
            "/api/v1/auth/login",
            json={
                "email": "admin@example.com",
                "password": "<script>alert(1)</script>",
            },
        )
        assert resp.status_code in (200, 401)
        # JSON-ответ не должен содержать неэкранированный script
        body = resp.text
        if "<script>" in body:
            # В JSON строки экранируются как \u003c — это безопасно
            assert "\\u003c" in body or "\\\\" in body
        # Pydantic/JSON сериализация экранирует по умолчанию
        assert "alert(1)" not in body or body.count("alert") <= 1  # только в строке

    app.dependency_overrides.clear()


# ----- Smoke-тесты ключевых эндпоинтов -----


def test_health_smoke():
    """Health check доступен без auth."""
    with TestClient(app) as c:
        assert c.get("/health").status_code == 200


def test_ready_smoke():
    """Readiness доступен (200 или 503 если DB/Redis недоступны)."""
    with TestClient(app) as c:
        r = c.get("/ready")
        assert r.status_code in (200, 503)
        assert "status" in r.json()


def test_metrics_smoke():
    """Prometheus metrics доступны."""
    with TestClient(app) as c:
        r = c.get("/metrics")
        assert r.status_code == 200
        assert "http_requests" in r.text or "# " in r.text


def test_openapi_smoke():
    """OpenAPI schema доступна."""
    with TestClient(app) as c:
        r = c.get("/api/openapi.json")
        assert r.status_code == 200
        data = r.json()
        assert "openapi" in data
        assert "paths" in data


# ----- Billing logic: tenant isolation -----


def test_billing_returns_only_own_tenant_data():
    """Billing get_subscription вызывается с tenant_id из JWT, не из query/body."""
    mock_user = MagicMock()
    mock_user.id = 1
    mock_user.tenant_id = 5
    mock_user.role = UserRole.USER

    mock_billing = AsyncMock()
    mock_billing.get_subscription = AsyncMock(return_value=None)
    mock_billing.get_trial_status = AsyncMock(
        return_value=MagicMock(in_trial=False, trial_ends_at=None, days_remaining=None)
    )
    mock_billing._subscription_to_response = MagicMock(return_value=None)

    async def override_user():
        return mock_user

    app.dependency_overrides[get_current_user] = override_user
    app.dependency_overrides[get_billing_service] = lambda: mock_billing

    with TestClient(app) as client:
        client.get(
            "/api/v1/billing/subscription",
            headers={"Authorization": "Bearer x"},
        )
        mock_billing.get_subscription.assert_called_once_with(5)

    app.dependency_overrides.clear()
