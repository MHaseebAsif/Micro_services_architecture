import json
from uuid import UUID

from helpers.redis_helper import redis_delete, redis_get, redis_setex
from shared.constants.redis_keys import session_cache


class SessionCacheHelper:
    """Cache active session metadata in Redis for fast validation."""

    async def cache_session(
        self,
        user_id: UUID,
        session_id: UUID,
        data: dict,
        ttl_seconds: int,
    ) -> None:
        key = session_cache(str(user_id), str(session_id))
        await redis_setex(key, ttl_seconds, json.dumps(data))

    async def get_session(self, user_id: UUID, session_id: UUID) -> dict | None:
        key = session_cache(str(user_id), str(session_id))
        raw = await redis_get(key)
        return json.loads(raw) if raw else None

    async def invalidate_session(self, user_id: UUID, session_id: UUID) -> None:
        await redis_delete(session_cache(str(user_id), str(session_id)))

    async def invalidate_all_user_sessions(self, user_id: UUID) -> None:
        from configs.redis import get_redis

        redis = get_redis()
        pattern = session_cache(str(user_id), "*")
        keys = []
        async for key in redis.scan_iter(match=pattern):
            keys.append(key)
        if keys:
            await redis.delete(*keys)
