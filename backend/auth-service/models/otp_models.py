from enum import Enum

from tortoise import fields, models


class OtpPurpose(str, Enum):
    SIGNUP = "signup"
    LOGIN = "login"
    PASSWORD_RESET = "password_reset"


class OtpVerification(models.Model):
    id = fields.UUIDField(pk=True)
    user = fields.ForeignKeyField(
        "models.User",
        related_name="otp_verifications",
        null=True,
        on_delete=fields.CASCADE,
    )
    email = fields.CharField(max_length=255, index=True)
    purpose = fields.CharEnumField(OtpPurpose, max_length=32, index=True)
    code_hash = fields.CharField(max_length=255)
    expires_at = fields.DatetimeField()
    attempts = fields.SmallIntField(default=0)
    max_attempts = fields.SmallIntField(default=5)
    is_used = fields.BooleanField(default=False, index=True)
    used_at = fields.DatetimeField(null=True)
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    deleted_at = fields.DatetimeField(null=True, index=True)

    class Meta:
        table = "otp_verifications"
        indexes = (
            ("email", "purpose"),
            ("email", "purpose", "expires_at"),
            ("created_at",),
        )

    @property
    def is_deleted(self) -> bool:
        return self.deleted_at is not None
