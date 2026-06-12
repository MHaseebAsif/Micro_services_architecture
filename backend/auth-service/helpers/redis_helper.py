from configs.redis import get_redis


async def redis_setex(key: str, ttl_seconds: int, value: str) -> None:
    redis = get_redis()
    await redis.setex(key, ttl_seconds, value)


async def redis_get(key: str) -> str | None:
    redis = get_redis()
    return await redis.get(key)


async def redis_delete(*keys: str) -> int:
    if not keys:
        return 0
    redis = get_redis()
    return await redis.delete(*keys)


async def redis_exists(key: str) -> bool:
    redis = get_redis()
    return await redis.exists(key) > 0


async def redis_ttl(key: str) -> int:
    redis = get_redis()
    ttl = await redis.ttl(key)
    return max(int(ttl), 0)


async def redis_incr_with_expiry(key: str, window_seconds: int) -> int:
    redis = get_redis()
    count = await redis.incr(key)
    if count == 1:
        await redis.expire(key, window_seconds)
    return count
