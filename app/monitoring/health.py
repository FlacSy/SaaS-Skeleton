"""Health checks для деплоя (liveness, readiness)."""

import asyncio

from sqlalchemy import text

from core.database.db import engine
from core.redis.redis_client import AsyncRedisClient


async def check_database() -> bool:
    """Проверка подключения к PostgreSQL."""
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        return True
    except Exception:
        return False


async def check_redis() -> bool:
    """Проверка подключения к Redis."""
    try:
        client = await AsyncRedisClient.get_client()
        await asyncio.wait_for(client.ping(), timeout=2)
        return True
    except Exception:
        return False


async def check_readiness() -> dict:
    """
    Readiness: DB + Redis.
    Для k8s/Docker: pod готов принимать трафик, если все зависимости доступны.
    """
    db_ok = await check_database()
    redis_ok = await check_redis()
    return {
        "status": "ok" if (db_ok and redis_ok) else "degraded",
        "database": "ok" if db_ok else "error",
        "redis": "ok" if redis_ok else "error",
    }
