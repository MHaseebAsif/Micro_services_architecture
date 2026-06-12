from uuid import UUID

from shared.events.base import BaseEvent


class DocumentUploadedEvent(BaseEvent):
    event_type: str = "document.uploaded"
    document_id: UUID
    storage_key: str
    mime_type: str


class DocumentParsedEvent(BaseEvent):
    event_type: str = "document.parsed"
    document_id: UUID
    collection_id: UUID | None = None
    chunk_count: int = 0


class DocumentIndexRequestedEvent(BaseEvent):
    event_type: str = "document.index_requested"
    document_id: UUID
    chunk_ids: list[UUID]
    chunk_texts: dict[str, str] = {}
    embedding_model: str = "text-embedding-3-small"


class DocumentIndexCompletedEvent(BaseEvent):
    event_type: str = "document.index_completed"
    document_id: UUID
    index_id: UUID
    chunk_count: int


class DocumentIndexFailedEvent(BaseEvent):
    event_type: str = "document.index_failed"
    document_id: UUID
    error_code: str
    retryable: bool = True


class DocumentDeletedEvent(BaseEvent):
    event_type: str = "document.deleted"
    document_id: UUID
    deleted_at: str
