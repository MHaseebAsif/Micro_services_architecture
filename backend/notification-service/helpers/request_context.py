from dataclasses import dataclass
from uuid import UUID

from fastapi import Header


@dataclass
class RequestContext:
    user_id: UUID | None
    tenant_id: UUID | None
    roles: list[str]


def get_request_context(
    x_user_id: str | None = Header(None, alias="X-User-Id"),
    x_tenant_id: str | None = Header(None, alias="X-Tenant-Id"),
    x_roles: str | None = Header(None, alias="X-Roles"),
) -> RequestContext:
    user_id = UUID(x_user_id) if x_user_id else None
    tenant_id = UUID(x_tenant_id) if x_tenant_id else None
    roles = [role.strip() for role in x_roles.split(",") if role.strip()] if x_roles else []
    return RequestContext(user_id=user_id, tenant_id=tenant_id, roles=roles)
