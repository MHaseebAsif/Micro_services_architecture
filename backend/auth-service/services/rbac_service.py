import json
from uuid import UUID

from configs.settings import settings
from helpers.redis_helper import redis_get, redis_setex
from models.rbac_models import Role, RolePermission, UserRole
from shared.constants.redis_keys import rbac_user_permissions, rbac_user_roles


class RbacService:
    """Resolve roles and permissions from DB with Redis caching for JWT claims."""

    async def get_user_roles(self, user_id: UUID) -> list[str]:
        cache_key = rbac_user_roles(str(user_id))
        cached = await redis_get(cache_key)
        if cached:
            return json.loads(cached)

        assignments = (
            await UserRole.filter(user_id=user_id, deleted_at__isnull=True)
            .prefetch_related("role")
            .all()
        )
        roles: list[str] = []
        for assignment in assignments:
            role: Role = await assignment.role
            if role.deleted_at is None:
                roles.append(role.slug)

        await redis_setex(cache_key, settings.rbac_cache_ttl_seconds, json.dumps(roles))
        return roles

    async def get_user_permissions(self, user_id: UUID) -> list[str]:
        cache_key = rbac_user_permissions(str(user_id))
        cached = await redis_get(cache_key)
        if cached:
            return json.loads(cached)

        assignments = (
            await UserRole.filter(user_id=user_id, deleted_at__isnull=True)
            .prefetch_related("role")
            .all()
        )
        role_ids = []
        for assignment in assignments:
            role: Role = await assignment.role
            if role.deleted_at is None:
                role_ids.append(role.id)

        if not role_ids:
            await redis_setex(cache_key, settings.rbac_cache_ttl_seconds, json.dumps([]))
            return []

        role_permissions = (
            await RolePermission.filter(role_id__in=role_ids, deleted_at__isnull=True)
            .prefetch_related("permission")
            .all()
        )
        permissions: set[str] = set()
        for rp in role_permissions:
            permission = await rp.permission
            if permission.deleted_at is None:
                permissions.add(permission.code)

        result = sorted(permissions)
        await redis_setex(cache_key, settings.rbac_cache_ttl_seconds, json.dumps(result))
        return result

    async def get_user_claims(self, user_id: UUID) -> tuple[list[str], list[str]]:
        roles = await self.get_user_roles(user_id)
        permissions = await self.get_user_permissions(user_id)
        return roles, permissions

    async def invalidate_cache(self, user_id: UUID) -> None:
        from helpers.redis_helper import redis_delete

        await redis_delete(
            rbac_user_roles(str(user_id)),
            rbac_user_permissions(str(user_id)),
        )
