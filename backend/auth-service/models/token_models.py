from tortoise import fields, models


class RefreshToken(models.Model):
    id = fields.UUIDField(pk=True)
    user = fields.ForeignKeyField(
        "models.User",
        related_name="refresh_tokens",
        on_delete=fields.CASCADE,
    )
    token_hash = fields.CharField(max_length=255, unique=True, index=True)
    session_id = fields.UUIDField(index=True)
    expires_at = fields.DatetimeField()
    is_revoked = fields.BooleanField(default=False, index=True)
    revoked_at = fields.DatetimeField(null=True)
    replaced_by = fields.ForeignKeyField(
        "models.RefreshToken",
        related_name="replaces",
        null=True,
        on_delete=fields.SET_NULL,
    )
    ip_address = fields.CharField(max_length=45, null=True)
    user_agent = fields.CharField(max_length=512, null=True)
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    deleted_at = fields.DatetimeField(null=True, index=True)

    class Meta:
        table = "refresh_tokens"
        indexes = (("user_id", "expires_at"),)

    @property
    def is_deleted(self) -> bool:
        return self.deleted_at is not None


class PasswordResetToken(models.Model):
    id = fields.UUIDField(pk=True)
    user = fields.ForeignKeyField(
        "models.User",
        related_name="password_reset_tokens",
        on_delete=fields.CASCADE,
    )
    token_hash = fields.CharField(max_length=255, unique=True, index=True)
    expires_at = fields.DatetimeField()
    is_used = fields.BooleanField(default=False, index=True)
    used_at = fields.DatetimeField(null=True)
    ip_requested = fields.CharField(max_length=45, null=True)
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    deleted_at = fields.DatetimeField(null=True, index=True)

    class Meta:
        table = "password_reset_tokens"
        indexes = (("user_id", "expires_at"),)

    @property
    def is_deleted(self) -> bool:
        return self.deleted_at is not None
