from tortoise import fields, models


class UserProfile(models.Model):
    id = fields.UUIDField(pk=True)
    email = fields.CharField(max_length=255, unique=True, index=True)
    full_name = fields.CharField(max_length=255, null=True)
    avatar_url = fields.CharField(max_length=512, null=True)
    tenant_id = fields.UUIDField(null=True)
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)

    class Meta:
        table = "user_profiles"


class Tenant(models.Model):
    id = fields.UUIDField(pk=True)
    name = fields.CharField(max_length=255)
    slug = fields.CharField(max_length=255, unique=True, index=True)
    owner_id = fields.UUIDField()
    created_at = fields.DatetimeField(auto_now_add=True)

    class Meta:
        table = "tenants"


class TenantMember(models.Model):
    id = fields.UUIDField(pk=True)
    tenant = fields.ForeignKeyField("models.Tenant", related_name="members")
    user_id = fields.UUIDField(index=True)
    role = fields.CharField(max_length=50, default="member")

    class Meta:
        table = "tenant_members"
        unique_together = (("tenant", "user_id"),)


class UserPreference(models.Model):
    id = fields.UUIDField(pk=True)
    user_id = fields.UUIDField(index=True)
    key = fields.CharField(max_length=255)
    value = fields.JSONField()

    class Meta:
        table = "user_preferences"
        unique_together = (("user_id", "key"),)


class ApiKey(models.Model):
    id = fields.UUIDField(pk=True)
    tenant_id = fields.UUIDField(index=True)
    user_id = fields.UUIDField(index=True)
    key_hash = fields.CharField(max_length=255)
    name = fields.CharField(max_length=255)
    scopes = fields.JSONField(default=list)
    expires_at = fields.DatetimeField(null=True)

    class Meta:
        table = "api_keys"
