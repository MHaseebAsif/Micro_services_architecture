from uuid import UUID

from shared.events.base import BaseEvent


class AIQueryCompletedEvent(BaseEvent):
    event_type: str = "ai.query_completed"
    query_id: UUID
    session_id: UUID | None = None
    latency_ms: int
    token_count: int
