from tortoise import fields, models


class Role(models.Model):
    id = fields.UUIDField(pk=True)
    name = fields.CharField(max_length=64, unique=True)
    slug = fields.CharField(max_length=64, unique=True, index=True)
    description = fields.TextField(null=True)
    is_system = fields.BooleanField(default=False)
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    deleted_at = fields.DatetimeField(null=True, index=True)

    user_roles: fields.ReverseRelation["UserRole"]
    role_permissions: fields.ReverseRelation["RolePermission"]

    class Meta:
        table = "roles"

    @property
    def is_deleted(self) -> bool:
        return self.deleted_at is not None


class Permission(models.Model):
    id = fields.UUIDField(pk=True)
    code = fields.CharField(max_length=128, unique=True, index=True)
    resource = fields.CharField(max_length=64, index=True)
    action = fields.CharField(max_length=32)
    description = fields.TextField(null=True)
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    deleted_at = fields.DatetimeField(null=True, index=True)

    role_permissions: fields.ReverseRelation["RolePermission"]

    class Meta:
        table = "permissions"
        unique_together = (("resource", "action"),)

    @property
    def is_deleted(self) -> bool:
        return self.deleted_at is not None


class UserRole(models.Model):
    id = fields.UUIDField(pk=True)
    user = fields.ForeignKeyField(
        "models.User",
        related_name="user_roles",
        on_delete=fields.CASCADE,
    )
    role = fields.ForeignKeyField(
        "models.Role",
        related_name="user_roles",
        on_delete=fields.RESTRICT,
    )
    assigned_by = fields.ForeignKeyField(
        "models.User",
        related_name="role_assignments_made",
        null=True,
        on_delete=fields.SET_NULL,
    )
    assigned_at = fields.DatetimeField(auto_now_add=True)
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    deleted_at = fields.DatetimeField(null=True, index=True)

    class Meta:
        table = "user_roles"
        unique_together = (("user_id", "role_id"),)
        indexes = (("user_id",), ("role_id",))

    @property
    def is_deleted(self) -> bool:
        return self.deleted_at is not None


class RolePermission(models.Model):
    role = fields.ForeignKeyField(
        "models.Role",
        related_name="role_permissions",
        on_delete=fields.CASCADE,
    )
    permission = fields.ForeignKeyField(
        "models.Permission",
        related_name="role_permissions",
        on_delete=fields.CASCADE,
    )
    granted_at = fields.DatetimeField(auto_now_add=True)
    created_at = fields.DatetimeField(auto_now_add=True)
    deleted_at = fields.DatetimeField(null=True)

    class Meta:
        table = "role_permissions"
        unique_together = (("role_id", "permission_id"),)
        indexes = (("permission_id",),)

    @property
    def is_deleted(self) -> bool:
        return self.deleted_at is not None
