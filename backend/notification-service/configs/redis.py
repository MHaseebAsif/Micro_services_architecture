import redis.asyncio as aioredis

from configs.settings import settings

redis_client: aioredis.Redis | None = None


async def connect_redis() -> aioredis.Redis:
    global redis_client
    redis_client = aioredis.from_url(settings.redis_url, decode_responses=True)
    return redis_client


async def disconnect_redis() -> None:
    global redis_client
    if redis_client:
        await redis_client.aclose()
        redis_client = None


def get_redis() -> aioredis.Redis:
    if redis_client is None:
        raise RuntimeError("Redis not connected")
    return redis_client
