from enum import Enum

from tortoise import fields, models


class NotificationChannel(str, Enum):
    EMAIL = "email"
    IN_APP = "in_app"


class NotificationStatus(str, Enum):
    PENDING = "pending"
    SENT = "sent"
    FAILED = "failed"


class DeliveryStatus(str, Enum):
    SUCCESS = "success"
    FAILED = "failed"


class NotificationTemplate(models.Model):
    id = fields.UUIDField(pk=True)
    name = fields.CharField(max_length=128, unique=True)
    channel = fields.CharEnumField(NotificationChannel)
    subject = fields.CharField(max_length=255, null=True)
    body_template = fields.TextField()
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)

    class Meta:
        table = "notification_templates"


class Notification(models.Model):
    id = fields.UUIDField(pk=True)
    user_id = fields.UUIDField(index=True)
    tenant_id = fields.UUIDField(null=True, index=True)
    channel = fields.CharEnumField(NotificationChannel)
    title = fields.CharField(max_length=255)
    body = fields.TextField()
    status = fields.CharEnumField(NotificationStatus, default=NotificationStatus.PENDING)
    is_read = fields.BooleanField(default=False)
    created_at = fields.DatetimeField(auto_now_add=True)

    class Meta:
        table = "notifications"


class DeliveryLog(models.Model):
    id = fields.UUIDField(pk=True)
    notification = fields.ForeignKeyField(
        "models.Notification", related_name="delivery_logs"
    )
    attempt = fields.IntField(default=1)
    status = fields.CharEnumField(DeliveryStatus)
    error_message = fields.TextField(null=True)
    created_at = fields.DatetimeField(auto_now_add=True)

    class Meta:
        table = "delivery_logs"


class UserNotificationPref(models.Model):
    id = fields.UUIDField(pk=True)
    user_id = fields.UUIDField(index=True)
    channel = fields.CharEnumField(NotificationChannel)
    enabled = fields.BooleanField(default=True)

    class Meta:
        table = "user_notification_prefs"
        unique_together = (("user_id", "channel"),)


class ProcessedEvent(models.Model):
    id = fields.UUIDField(pk=True)
    event_id = fields.UUIDField(unique=True, index=True)
    event_type = fields.CharField(max_length=128, index=True)
    processed_at = fields.DatetimeField(auto_now_add=True)

    class Meta:
        table = "processed_events"
