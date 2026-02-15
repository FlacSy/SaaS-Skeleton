"""Monitoring API: health checks и метрики."""

from fastapi import APIRouter, Response
from fastapi.responses import JSONResponse

from app.monitoring.health import check_readiness
from app.monitoring.metrics import get_metrics_output

router = APIRouter(prefix="/monitoring", tags=["Monitoring"])


@router.get("/health")
async def health_liveness():
    """
    Liveness: приложение живо.
    Используется k8s/Docker для проверки, что процесс не завис.
    """
    return {"status": "ok"}


@router.get("/ready")
async def health_readiness():
    """
    Readiness: приложение готово принимать трафик.
    Проверяет DB и Redis. При недоступности зависимостей — 503.
    """
    result = await check_readiness()
    if result["status"] == "degraded":
        return JSONResponse(
            status_code=503,
            content={"status": "degraded", **result},
        )
    return result


@router.get("/metrics")
async def metrics():
    """Prometheus-метрики: RPS, latency, ошибки."""
    body, content_type = get_metrics_output()
    return Response(content=body, media_type=content_type)
