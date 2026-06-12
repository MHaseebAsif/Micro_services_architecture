from uuid import UUID

from pydantic import BaseModel, Field


class EmbedRequest(BaseModel):
    text: str = Field(min_length=1)
    tenant_id: UUID
    document_id: UUID
    chunk_id: UUID
    index_id: UUID | None = None
    embedding_model: str | None = None


class EmbedResponse(BaseModel):
    embedding_id: UUID
    dimensions: int


class RetrieveRequest(BaseModel):
    query: str = Field(min_length=1)
    tenant_id: UUID
    index_id: UUID | None = None
    top_k: int = Field(default=5, ge=1, le=50)


class RetrievalResult(BaseModel):
    document_id: UUID
    chunk_id: UUID
    score: float
    embedding_id: UUID
    text: str | None = None


class RetrieveResponse(BaseModel):
    query: str
    results: list[RetrievalResult]
    latency_ms: int


class IndexRequest(BaseModel):
    document_id: UUID
    tenant_id: UUID
    chunk_ids: list[UUID] = Field(min_length=1)
    chunk_texts: dict[str, str] = Field(default_factory=dict)
    embedding_model: str | None = None


class IndexResponse(BaseModel):
    job_id: UUID
    status: str
    chunk_count: int


class MessageResponse(BaseModel):
    message: str
