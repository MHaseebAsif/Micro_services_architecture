from tortoise import fields, models


class User(models.Model):
    id = fields.UUIDField(pk=True)
    email = fields.CharField(max_length=255, unique=True, index=True)
    full_name = fields.CharField(max_length=255)
    password_hash = fields.CharField(max_length=255)
    phone = fields.CharField(max_length=20, null=True)
    is_verified = fields.BooleanField(default=False)
    is_active = fields.BooleanField(default=True, index=True)
    email_verified_at = fields.DatetimeField(null=True)
    last_login_at = fields.DatetimeField(null=True)
    failed_login_attempts = fields.SmallIntField(default=0)
    locked_until = fields.DatetimeField(null=True)
    default_tenant_id = fields.UUIDField(null=True)
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    deleted_at = fields.DatetimeField(null=True, index=True)

    user_roles: fields.ReverseRelation["UserRole"]
    refresh_tokens: fields.ReverseRelation["RefreshToken"]
    otp_verifications: fields.ReverseRelation["OtpVerification"]
    password_reset_tokens: fields.ReverseRelation["PasswordResetToken"]

    class Meta:
        table = "users"
        indexes = (("created_at",),)

    @property
    def is_deleted(self) -> bool:
        return self.deleted_at is not None
