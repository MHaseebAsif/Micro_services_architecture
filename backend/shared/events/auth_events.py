from datetime import datetime
from uuid import UUID

from pydantic import EmailStr

from shared.events.base import BaseEvent


# --- Canonical event schemas (STEP 15 routing keys) ---


class UserCreatedEvent(BaseEvent):
    event_type: str = "user.created"
    user_id: UUID
    email: EmailStr
    full_name: str = ""


class UserVerifiedEvent(BaseEvent):
    event_type: str = "user.verified"
    user_id: UUID
    email: EmailStr


class ForgotPasswordEvent(BaseEvent):
    event_type: str = "forgot.password"
    user_id: UUID
    email: EmailStr
    reset_token_ref: str
    expires_at: datetime


class PasswordChangedEvent(BaseEvent):
    event_type: str = "password.changed"
    user_id: UUID
    email: EmailStr


# --- Legacy / supplementary events (backward compatibility) ---


class UserRegisteredEvent(BaseEvent):
    event_type: str = "user.registered"
    user_id: UUID
    email: EmailStr
    full_name: str = ""


class OtpSentEvent(BaseEvent):
    event_type: str = "auth.otp_sent"
    user_id: UUID
    email: EmailStr
    purpose: str
    otp_ref: str


class PasswordResetRequestedEvent(BaseEvent):
    event_type: str = "auth.password_reset_requested"
    user_id: UUID
    email: EmailStr
    reset_token_ref: str
    expires_at: datetime


class EmailVerificationSentEvent(BaseEvent):
    event_type: str = "auth.email_verification_sent"
    user_id: UUID
    email: EmailStr
    verification_ref: str


class LegacyUserVerifiedEvent(BaseEvent):
    event_type: str = "auth.user_verified"
    user_id: UUID
    email: EmailStr
