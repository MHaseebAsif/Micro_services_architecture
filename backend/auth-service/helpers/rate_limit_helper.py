from helpers.redis_helper import redis_delete, redis_incr_with_expiry


class RateLimitHelper:
    """Sliding-window rate limiter backed by Redis INCR + EXPIRE."""

    async def is_allowed(self, key: str, limit: int, window_seconds: int) -> bool:
        count = await redis_incr_with_expiry(key, window_seconds)
        return count <= limit

    async def remaining(self, key: str, limit: int) -> int:
        from helpers.redis_helper import redis_get

        value = await redis_get(key)
        count = int(value) if value else 0
        return max(limit - count, 0)

    async def reset(self, key: str) -> None:
        await redis_delete(key)
