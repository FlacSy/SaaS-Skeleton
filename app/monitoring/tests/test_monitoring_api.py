"""Тесты health checks и метрик."""

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client():
    from main import app

    with TestClient(app) as c:
        yield c


def test_health_liveness(client: TestClient):
    """GET /health — всегда 200 (liveness)."""
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_health_v1_endpoint(client: TestClient):
    """GET /api/v1/monitoring/health — 200."""
    resp = client.get("/api/v1/monitoring/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_ready_returns_structure(client: TestClient):
    """GET /ready — возвращает database, redis, status."""
    resp = client.get("/ready")
    data = resp.json()
    assert "status" in data
    assert "database" in data
    assert "redis" in data
    assert data["status"] in ("ok", "degraded")


def test_metrics_prometheus_format(client: TestClient):
    """GET /metrics — Prometheus text format."""
    resp = client.get("/metrics")
    assert resp.status_code == 200
    assert "text/plain" in resp.headers.get("content-type", "")
    body = resp.text
    assert "http_requests_total" in body or "#" in body
