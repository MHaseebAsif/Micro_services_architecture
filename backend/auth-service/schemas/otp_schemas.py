from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, field_validator

from models.otp_models import OtpPurpose


class VerifyOtpRequest(BaseModel):
    email: EmailStr
    otp: str = Field(min_length=4, max_length=8, description="OTP code")

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.lower().strip()

    @field_validator("otp")
    @classmethod
    def strip_otp(cls, value: str) -> str:
        return value.strip()


class ResendOtpRequest(BaseModel):
    email: EmailStr
    purpose: OtpPurpose = OtpPurpose.SIGNUP

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.lower().strip()


class VerifyOtpResponse(BaseModel):
    user_id: UUID
    email: EmailStr
    is_verified: bool
    message: str = "Email verified successfully"


class ResendOtpResponse(BaseModel):
    email: EmailStr
    message: str = "A new OTP has been sent to your email."
    otp_expires_in_seconds: int
    retry_after_seconds: int | None = None
