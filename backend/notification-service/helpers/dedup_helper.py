from uuid import UUID

from configs.redis import get_redis
from configs.settings import settings
from shared.constants.redis_keys import notification_dedup


async def is_event_processed(event_id: UUID) -> bool:
    redis = get_redis()
    key = notification_dedup(str(event_id))
    return await redis.exists(key) == 1


async def mark_event_processed(event_id: UUID) -> None:
    redis = get_redis()
    key = notification_dedup(str(event_id))
    await redis.set(key, "1", ex=settings.dedup_ttl_seconds)


async def try_acquire_event(event_id: UUID) -> bool:
    redis = get_redis()
    key = notification_dedup(str(event_id))
    return await redis.set(key, "1", ex=settings.dedup_ttl_seconds, nx=True)
