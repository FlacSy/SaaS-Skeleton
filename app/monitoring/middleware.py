"""Middleware для сбора метрик (RPS, latency, ошибки)."""

import time

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

from app.monitoring.metrics import (
    HTTP_ERRORS_TOTAL,
    HTTP_REQUEST_LATENCY,
    HTTP_REQUESTS_TOTAL,
)

# Пути, которые не логируем в метриках (частые health checks)
SKIP_PATHS = {
    "/api/docs",
    "/api/redoc",
    "/api/openapi.json",
    "/favicon.ico",
    "/health",
    "/ready",
    "/metrics",
    "/api/v1/monitoring/health",
    "/api/v1/monitoring/ready",
    "/api/v1/monitoring/metrics",
}


class PrometheusMiddleware(BaseHTTPMiddleware):
    """Собирает метрики: количество запросов, латенси, ошибки."""

    async def dispatch(self, request: Request, call_next):
        path = request.url.path
        method = request.method

        if path in SKIP_PATHS:
            return await call_next(request)

        start = time.perf_counter()
        response = await call_next(request)
        latency = time.perf_counter() - start
        status = response.status_code

        HTTP_REQUESTS_TOTAL.labels(method=method, path=path, status=status).inc()
        HTTP_REQUEST_LATENCY.labels(method=method, path=path).observe(latency)
        if status >= 400:
            HTTP_ERRORS_TOTAL.labels(method=method, path=path, status=status).inc()

        return response
