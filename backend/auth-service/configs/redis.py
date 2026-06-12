import logging

import redis.asyncio as aioredis
from redis.asyncio.connection import ConnectionPool

from configs.settings import settings

logger = logging.getLogger(__name__)

redis_pool: ConnectionPool | None = None
redis_client: aioredis.Redis | None = None


async def connect_redis() -> aioredis.Redis:
    """Initialize Redis connection pool (production connection manager)."""
    global redis_pool, redis_client

    redis_pool = ConnectionPool.from_url(
        settings.redis_url,
        decode_responses=True,
        max_connections=settings.redis_max_connections,
        socket_timeout=settings.redis_socket_timeout,
        socket_connect_timeout=settings.redis_socket_timeout,
        health_check_interval=30,
        retry_on_timeout=True,
    )
    redis_client = aioredis.Redis(connection_pool=redis_pool)
    await redis_client.ping()
    logger.info("Redis connected")
    return redis_client


async def disconnect_redis() -> None:
    global redis_pool, redis_client
    if redis_client:
        await redis_client.aclose()
        redis_client = None
    if redis_pool:
        await redis_pool.disconnect()
        redis_pool = None
    logger.info("Redis disconnected")


def get_redis() -> aioredis.Redis:
    if redis_client is None:
        raise RuntimeError("Redis not connected")
    return redis_client


async def redis_health_check() -> bool:
    try:
        redis = get_redis()
        return await redis.ping()
    except Exception:
        return False
