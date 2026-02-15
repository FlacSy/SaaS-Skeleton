"""Интеграционные тесты monitoring (health, ready, metrics)."""

import pytest


@pytest.mark.asyncio
async def test_health_integration(client):
    """GET /health — 200."""
    resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_ready_integration(client):
    """GET /ready — 200 или 503."""
    resp = await client.get("/ready")
    assert resp.status_code in (200, 503)
    data = resp.json()
    assert "status" in data
    assert "database" in data
    assert "redis" in data


@pytest.mark.asyncio
async def test_metrics_integration(client):
    """GET /metrics — Prometheus format."""
    resp = await client.get("/metrics")
    assert resp.status_code == 200
    assert "text/plain" in resp.headers.get("content-type", "")
    assert "http_requests" in resp.text or "# " in resp.text
