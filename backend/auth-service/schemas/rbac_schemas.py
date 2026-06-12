from uuid import UUID

from pydantic import BaseModel, Field


class RolesResponse(BaseModel):
    user_id: UUID
    roles: list[str] = Field(default_factory=list)


class PermissionsResponse(BaseModel):
    user_id: UUID
    permissions: list[str] = Field(default_factory=list)


class AssignRoleRequest(BaseModel):
    user_id: UUID
    role_slug: str
