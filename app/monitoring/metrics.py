"""Prometheus-метрики: RPS, latency, ошибки."""

from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

# Количество запросов
HTTP_REQUESTS_TOTAL = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "path", "status"],
)

# Латенси (секунды)
HTTP_REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "path"],
    buckets=(0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0),
)

# Ошибки (4xx, 5xx)
HTTP_ERRORS_TOTAL = Counter(
    "http_errors_total",
    "Total HTTP errors (4xx, 5xx)",
    ["method", "path", "status"],
)


def get_metrics_output() -> tuple[bytes, str]:
    """Возвращает (body, content_type) для ответа /metrics."""
    return generate_latest(), CONTENT_TYPE_LATEST
