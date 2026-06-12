import re
from uuid import UUID, uuid4

from helpers.cache_helper import invalidate_profile, set_cached_profile
from helpers.event_publisher import publish_event
from models.user_models import Tenant, TenantMember, UserProfile
from schemas.user_schemas import TenantCreateRequest, UserProfileUpdateRequest
from shared.events.user_events import UserProfileUpdatedEvent
from shared.exceptions.base_exceptions import ConflictError, ForbiddenError, NotFoundError


def _slugify(value: str) -> str:
    slug = value.lower().strip()
    slug = re.sub(r"[^\w\s-]", "", slug)
    slug = re.sub(r"[\s_-]+", "-", slug)
    return slug.strip("-")


def _profile_to_dict(profile: UserProfile) -> dict:
    return {
        "id": str(profile.id),
        "email": profile.email,
        "full_name": profile.full_name,
        "avatar_url": profile.avatar_url,
        "tenant_id": str(profile.tenant_id) if profile.tenant_id else None,
        "created_at": profile.created_at.isoformat(),
        "updated_at": profile.updated_at.isoformat(),
    }


class UserService:
    async def get_profile(self, user_id: UUID) -> UserProfile:
        profile = await UserProfile.get_or_none(id=user_id)
        if not profile:
            raise NotFoundError("User profile not found")

        await set_cached_profile(str(user_id), _profile_to_dict(profile))
        return profile

    async def update_profile(self, user_id: UUID, data: UserProfileUpdateRequest) -> UserProfile:
        profile = await UserProfile.get_or_none(id=user_id)
        if not profile:
            raise NotFoundError("User profile not found")

        changed_fields: list[str] = []
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            if getattr(profile, field) != value:
                setattr(profile, field, value)
                changed_fields.append(field)

        if not changed_fields:
            return profile

        await profile.save()
        await invalidate_profile(str(user_id))

        await publish_event(
            "user.profile_updated",
            UserProfileUpdatedEvent(
                user_id=user_id,
                changed_fields=changed_fields,
                tenant_id=profile.tenant_id,
            ),
        )
        return profile

    async def list_tenants(self, user_id: UUID) -> list[Tenant]:
        memberships = await TenantMember.filter(user_id=user_id).prefetch_related("tenant")
        return [membership.tenant for membership in memberships]

    async def create_tenant(self, user_id: UUID, data: TenantCreateRequest) -> Tenant:
        base_slug = _slugify(data.name)
        slug = base_slug
        suffix = 1
        while await Tenant.filter(slug=slug).exists():
            slug = f"{base_slug}-{suffix}"
            suffix += 1

        tenant = await Tenant.create(
            id=uuid4(),
            name=data.name,
            slug=slug,
            owner_id=user_id,
        )
        await TenantMember.create(
            id=uuid4(),
            tenant=tenant,
            user_id=user_id,
            role="owner",
        )
        return tenant

    async def get_profile_for_viewer(self, viewer_id: UUID, target_id: UUID) -> UserProfile:
        if viewer_id == target_id:
            return await self.get_profile(target_id)

        shared_tenant = await TenantMember.filter(user_id=viewer_id).values_list("tenant_id", flat=True)
        if not shared_tenant:
            raise ForbiddenError("Cannot view this user profile")

        is_member = await TenantMember.filter(
            user_id=target_id,
            tenant_id__in=shared_tenant,
        ).exists()
        if not is_member:
            raise ForbiddenError("Cannot view this user profile")

        return await self.get_profile(target_id)
