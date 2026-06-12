from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class AuthUserResponse(BaseModel):
    id: UUID
    email: EmailStr
    is_verified: bool
    default_tenant_id: UUID | None

    model_config = {"from_attributes": True}


class MessageResponse(BaseModel):
    message: str
