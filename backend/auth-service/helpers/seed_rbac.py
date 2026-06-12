import logging
from uuid import uuid4

from models.rbac_models import Permission, Role, RolePermission

logger = logging.getLogger(__name__)

DEFAULT_ROLES = [
    {"name": "Member", "slug": "member", "description": "Standard user"},
    {"name": "Admin", "slug": "admin", "description": "Tenant administrator"},
    {"name": "Super Admin", "slug": "super_admin", "description": "Platform administrator"},
]

DEFAULT_PERMISSIONS = [
    {"code": "documents:read", "resource": "documents", "action": "read"},
    {"code": "documents:write", "resource": "documents", "action": "write"},
    {"code": "users:read", "resource": "users", "action": "read"},
    {"code": "users:write", "resource": "users", "action": "write"},
]

ROLE_PERMISSIONS = {
    "member": ["documents:read", "users:read"],
    "admin": ["documents:read", "documents:write", "users:read", "users:write"],
    "super_admin": ["documents:read", "documents:write", "users:read", "users:write"],
}


async def seed_rbac_if_empty() -> None:
    from tortoise import Tortoise

    conn = Tortoise.get_connection("default")
    await conn.execute_query("SELECT pg_advisory_lock(424242)")
    try:
        if await Role.filter(deleted_at__isnull=True).exists():
            return

        logger.info("Seeding default RBAC roles and permissions...")
        permissions: dict[str, Permission] = {}
        for item in DEFAULT_PERMISSIONS:
            perm = await Permission.create(id=uuid4(), **item, description=item["code"])
            permissions[item["code"]] = perm

        roles: dict[str, Role] = {}
        for item in DEFAULT_ROLES:
            role = await Role.create(id=uuid4(), is_system=True, **item)
            roles[item["slug"]] = role

        for role_slug, perm_codes in ROLE_PERMISSIONS.items():
            role = roles[role_slug]
            for code in perm_codes:
                perm = permissions[code]
                await RolePermission.create(role=role, permission=perm)

        logger.info("RBAC seed complete")
    finally:
        await conn.execute_query("SELECT pg_advisory_unlock(424242)")
