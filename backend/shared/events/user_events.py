from uuid import UUID

from shared.events.base import BaseEvent


class UserProfileUpdatedEvent(BaseEvent):
    event_type: str = "user.profile_updated"
    user_id: UUID
    changed_fields: list[str]


class UserDeletedEvent(BaseEvent):
    event_type: str = "user.deleted"
    user_id: UUID
    deleted_at: str


class UserRoleChangedEvent(BaseEvent):
    event_type: str = "user.role_changed"
    user_id: UUID
    new_role: str
