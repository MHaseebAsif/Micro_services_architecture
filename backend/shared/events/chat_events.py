from uuid import UUID

from shared.events.base import BaseEvent


class ChatMessageSentEvent(BaseEvent):
    event_type: str = "chat.message_sent"
    session_id: UUID
    user_id: UUID


class ChatSessionCreatedEvent(BaseEvent):
    event_type: str = "chat.session_created"
    session_id: UUID
    user_id: UUID
