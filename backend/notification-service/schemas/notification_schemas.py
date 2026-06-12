from uuid import UUID

from pydantic import BaseModel, EmailStr, Field

from models.notification_models import NotificationChannel, NotificationStatus


class NotificationResponse(BaseModel):
    id: UUID
    user_id: UUID
    channel: NotificationChannel
    title: str
    body: str
    status: NotificationStatus
    is_read: bool
    created_at: str

    model_config = {"from_attributes": True}


class TemplateCreate(BaseModel):
    name: str = Field(min_length=1, max_length=128)
    channel: NotificationChannel
    subject: str | None = None
    body_template: str


class TemplateUpdate(BaseModel):
    name: str | None = None
    channel: NotificationChannel | None = None
    subject: str | None = None
    body_template: str | None = None


class TemplateResponse(BaseModel):
    id: UUID
    name: str
    channel: NotificationChannel
    subject: str | None
    body_template: str

    model_config = {"from_attributes": True}


class SendTestEmailRequest(BaseModel):
    email: EmailStr
    template: str = Field(description="otp_email | welcome_email | password_reset_email")
