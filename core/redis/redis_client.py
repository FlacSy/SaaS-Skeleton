import os

from redis.asyncio import Redis


class AsyncRedisClient:
    """Асинхронный Redis-клиент (singleton)."""

    _client: Redis | None = None

    @classmethod
    async def get_client(cls) -> Redis:
        url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
        if cls._client is None:
            cls._client = Redis.from_url(url, decode_responses=True)
        return cls._client

    @classmethod
    async def close(cls) -> None:
        if cls._client is not None:
            await cls._client.aclose()
            cls._client = None
