from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from models.document_models import DocumentStatus


class DocumentUploadRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=500)
    filename: str = Field(..., min_length=1, max_length=255)
    mime_type: str = Field(..., min_length=1, max_length=255)
    file_size: int = Field(..., gt=0)
    collection_id: UUID | None = None


class DocumentStatusUpdateRequest(BaseModel):
    status: DocumentStatus


class DocumentUpdateRequest(BaseModel):
    title: str | None = Field(None, min_length=1, max_length=500)
    enabled: bool | None = None


class PresignedUploadResponse(BaseModel):
    upload_url: str
    storage_key: str
    method: str
    headers: dict[str, str]
    expires_in: int


class DocumentResponse(BaseModel):
    id: UUID
    tenant_id: UUID
    collection_id: UUID | None
    title: str
    filename: str
    mime_type: str
    storage_key: str
    status: DocumentStatus
    enabled: bool
    file_size: int
    uploaded_by: UUID
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DocumentUploadResponse(BaseModel):
    document: DocumentResponse
    upload: PresignedUploadResponse


class DocumentListResponse(BaseModel):
    items: list[DocumentResponse]
    total: int


class EnabledDocumentIdsResponse(BaseModel):
    document_ids: list[UUID]
