from uuid import UUID, uuid4

from helpers.cache_helper import get_cached_rbac, invalidate_rbac, set_cached_rbac
from helpers.event_publisher import publish_event
from models.user_models import Tenant, TenantMember
from schemas.user_schemas import TenantUpdateRequest
from shared.events.user_events import UserRoleChangedEvent
from shared.exceptions.base_exceptions import ConflictError, ForbiddenError, NotFoundError

ROLE_PERMISSIONS: dict[str, list[str]] = {
    "owner": ["tenant:read", "tenant:write", "tenant:delete", "member:read", "member:write", "member:delete"],
    "admin": ["tenant:read", "tenant:write", "member:read", "member:write"],
    "member": ["tenant:read", "member:read"],
}

ROLE_RANK = {"member": 1, "admin": 2, "owner": 3}


class TenantService:
    async def get_tenant(self, tenant_id: UUID, user_id: UUID) -> Tenant:
        await self._require_member(tenant_id, user_id)
        tenant = await Tenant.get_or_none(id=tenant_id)
        if not tenant:
            raise NotFoundError("Tenant not found")
        return tenant

    async def update_tenant(self, tenant_id: UUID, user_id: UUID, data: TenantUpdateRequest) -> Tenant:
        membership = await self._require_member(tenant_id, user_id)
        if membership.role not in ("owner", "admin"):
            raise ForbiddenError("Insufficient permissions to update tenant")

        tenant = await Tenant.get_or_none(id=tenant_id)
        if not tenant:
            raise NotFoundError("Tenant not found")

        tenant.name = data.name
        await tenant.save()
        return tenant

    async def delete_tenant(self, tenant_id: UUID, user_id: UUID) -> None:
        membership = await self._require_member(tenant_id, user_id)
        if membership.role != "owner":
            raise ForbiddenError("Only the tenant owner can delete the tenant")

        tenant = await Tenant.get_or_none(id=tenant_id)
        if not tenant:
            raise NotFoundError("Tenant not found")

        members = await TenantMember.filter(tenant_id=tenant_id)
        for member in members:
            await invalidate_rbac(str(tenant_id), str(member.user_id))

        await tenant.delete()

    async def list_members(self, tenant_id: UUID, user_id: UUID) -> list[TenantMember]:
        await self._require_member(tenant_id, user_id)
        return await TenantMember.filter(tenant_id=tenant_id)

    async def add_member(self, tenant_id: UUID, actor_id: UUID, member_user_id: UUID, role: str) -> TenantMember:
        actor_membership = await self._require_member(tenant_id, actor_id)
        if actor_membership.role not in ("owner", "admin"):
            raise ForbiddenError("Insufficient permissions to add members")

        if role == "owner" and actor_membership.role != "owner":
            raise ForbiddenError("Only the tenant owner can assign the owner role")

        if await TenantMember.filter(tenant_id=tenant_id, user_id=member_user_id).exists():
            raise ConflictError("User is already a member of this tenant")

        member = await TenantMember.create(
            id=uuid4(),
            tenant_id=tenant_id,
            user_id=member_user_id,
            role=role,
        )
        await invalidate_rbac(str(tenant_id), str(member_user_id))
        return member

    async def change_role(
        self,
        tenant_id: UUID,
        actor_id: UUID,
        target_user_id: UUID,
        new_role: str,
    ) -> TenantMember:
        actor_membership = await self._require_member(tenant_id, actor_id)
        if actor_membership.role not in ("owner", "admin"):
            raise ForbiddenError("Insufficient permissions to change roles")

        if new_role == "owner" and actor_membership.role != "owner":
            raise ForbiddenError("Only the tenant owner can assign the owner role")

        membership = await TenantMember.get_or_none(tenant_id=tenant_id, user_id=target_user_id)
        if not membership:
            raise NotFoundError("Tenant member not found")

        if membership.role == "owner" and actor_membership.role != "owner":
            raise ForbiddenError("Cannot change the owner's role")

        if ROLE_RANK.get(new_role, 0) > ROLE_RANK.get(actor_membership.role, 0):
            raise ForbiddenError("Cannot assign a role higher than your own")

        membership.role = new_role
        await membership.save()
        await invalidate_rbac(str(tenant_id), str(target_user_id))

        await publish_event(
            "user.role_changed",
            UserRoleChangedEvent(
                user_id=target_user_id,
                new_role=new_role,
                tenant_id=tenant_id,
            ),
        )
        return membership

    async def get_rbac(self, tenant_id: UUID, user_id: UUID) -> dict:
        cached = await get_cached_rbac(str(tenant_id), str(user_id))
        if cached:
            return cached

        membership = await self._require_member(tenant_id, user_id)
        rbac = {
            "tenant_id": str(tenant_id),
            "user_id": str(user_id),
            "role": membership.role,
            "permissions": ROLE_PERMISSIONS.get(membership.role, []),
        }
        await set_cached_rbac(str(tenant_id), str(user_id), rbac)
        return rbac

    async def _require_member(self, tenant_id: UUID, user_id: UUID) -> TenantMember:
        membership = await TenantMember.get_or_none(tenant_id=tenant_id, user_id=user_id)
        if not membership:
            raise ForbiddenError("Not a member of this tenant")
        return membership
