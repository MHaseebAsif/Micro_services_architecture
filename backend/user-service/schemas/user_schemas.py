from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class UserProfileResponse(BaseModel):
    id: UUID
    email: EmailStr
    full_name: str | None
    avatar_url: str | None
    tenant_id: UUID | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class UserProfileUpdateRequest(BaseModel):
    full_name: str | None = Field(default=None, min_length=1, max_length=255)
    avatar_url: str | None = Field(default=None, max_length=512)


class TenantResponse(BaseModel):
    id: UUID
    name: str
    slug: str
    owner_id: UUID
    created_at: datetime

    model_config = {"from_attributes": True}


class TenantCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=255)


class TenantUpdateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=255)


class TenantMemberResponse(BaseModel):
    id: UUID
    tenant_id: UUID
    user_id: UUID
    role: str

    model_config = {"from_attributes": True}


class AddMemberRequest(BaseModel):
    user_id: UUID
    role: str = Field(default="member", pattern="^(owner|admin|member)$")


class ChangeRoleRequest(BaseModel):
    role: str = Field(pattern="^(owner|admin|member)$")


class RBACResponse(BaseModel):
    tenant_id: UUID
    user_id: UUID
    role: str
    permissions: list[str]
