import json

from configs.redis import get_redis
from configs.settings import settings
from shared.constants.redis_keys import tenant_rbac, user_profile


async def get_cached_profile(user_id: str) -> dict | None:
    raw = await get_redis().get(user_profile(user_id))
    if raw is None:
        return None
    return json.loads(raw)


async def set_cached_profile(user_id: str, data: dict) -> None:
    await get_redis().setex(
        user_profile(user_id),
        settings.profile_cache_ttl_seconds,
        json.dumps(data),
    )


async def invalidate_profile(user_id: str) -> None:
    await get_redis().delete(user_profile(user_id))


async def get_cached_rbac(tenant_id: str, user_id: str) -> dict | None:
    raw = await get_redis().get(tenant_rbac(tenant_id, user_id))
    if raw is None:
        return None
    return json.loads(raw)


async def set_cached_rbac(tenant_id: str, user_id: str, data: dict) -> None:
    await get_redis().setex(
        tenant_rbac(tenant_id, user_id),
        settings.rbac_cache_ttl_seconds,
        json.dumps(data),
    )


async def invalidate_rbac(tenant_id: str, user_id: str) -> None:
    await get_redis().delete(tenant_rbac(tenant_id, user_id))
