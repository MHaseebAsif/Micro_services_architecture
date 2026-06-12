from uuid import UUID

from shared.events.base import BaseEvent


class NotificationSentEvent(BaseEvent):
    event_type: str = "notification.sent"
    notification_id: UUID
    channel: str
    user_id: UUID


class NotificationFailedEvent(BaseEvent):
    event_type: str = "notification.failed"
    notification_id: UUID
    error: str
    retry_count: int
