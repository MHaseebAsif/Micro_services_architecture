from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class CreateChatRequest(BaseModel):
    tenant_id: UUID
    user_id: UUID
    title: str = Field(default="New Chat", max_length=255)
    model_name: str | None = None
    temperature: float | None = None
    max_tokens: int | None = None


class ChatSessionResponse(BaseModel):
    id: UUID
    tenant_id: UUID
    user_id: UUID
    title: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class SendMessageRequest(BaseModel):
    content: str = Field(min_length=1)
    user_id: UUID


class CitationResponse(BaseModel):
    id: UUID
    document_id: UUID
    chunk_id: UUID
    score: float

    model_config = {"from_attributes": True}


class MessageResponse(BaseModel):
    id: UUID
    session_id: UUID
    role: str
    content: str
    created_at: datetime
    citations: list[CitationResponse] = []

    model_config = {"from_attributes": True}


class ChatHistoryResponse(BaseModel):
    session: ChatSessionResponse
    messages: list[MessageResponse]
