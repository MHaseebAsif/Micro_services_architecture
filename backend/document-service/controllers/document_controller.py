from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, Header, Query, UploadFile

from helpers.request_context import require_context
from models.document_models import DocumentStatus
from schemas.document_schemas import (
    DocumentListResponse,
    DocumentResponse,
    DocumentStatusUpdateRequest,
    DocumentUpdateRequest,
    DocumentUploadRequest,
    DocumentUploadResponse,
    EnabledDocumentIdsResponse,
    PresignedUploadResponse,
)
from services.document_service import DocumentService
from shared.exceptions.base_exceptions import NotFoundError, ServiceError, ValidationError

router = APIRouter(prefix="/api/v1/documents", tags=["documents"])
document_service = DocumentService()


async def _require_context(
    x_tenant_id: UUID = Header(...),
    x_user_id: UUID = Header(...),
) -> None:
    require_context(x_tenant_id, x_user_id)


@router.post("/upload", response_model=DocumentResponse, status_code=201)
async def upload_document_file(
    file: UploadFile = File(...),
    title: str | None = Form(None),
    collection_id: UUID | None = Form(None),
    _: None = Depends(_require_context),
) -> DocumentResponse:
    try:
        content = await file.read()
        if not content:
            raise ValidationError("Uploaded file is empty")

        filename = file.filename or "document.txt"
        doc_title = (title or filename).strip()
        mime_type = file.content_type or "application/octet-stream"
        document = await document_service.upload_and_process(
            title=doc_title,
            filename=filename,
            mime_type=mime_type,
            content=content,
            collection_id=collection_id,
        )
        return DocumentResponse.model_validate(document)
    except ServiceError as exc:
        raise _http_error(exc)


@router.post("", response_model=DocumentUploadResponse, status_code=201)
async def upload_document(
    data: DocumentUploadRequest,
    _: None = Depends(_require_context),
) -> DocumentUploadResponse:
    try:
        document, presigned = await document_service.create_upload(data)
        return DocumentUploadResponse(
            document=DocumentResponse.model_validate(document),
            upload=PresignedUploadResponse(**presigned),
        )
    except ServiceError as exc:
        raise _http_error(exc)


@router.get("/internal/enabled-ids", response_model=EnabledDocumentIdsResponse, include_in_schema=False)
async def internal_enabled_document_ids(
    tenant_id: UUID = Query(...),
) -> EnabledDocumentIdsResponse:
    document_ids = await document_service.get_enabled_document_ids(tenant_id)
    return EnabledDocumentIdsResponse(document_ids=document_ids)


@router.get("", response_model=DocumentListResponse)
async def list_documents(
    collection_id: UUID | None = None,
    status: DocumentStatus | None = None,
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    _: None = Depends(_require_context),
) -> DocumentListResponse:
    try:
        documents, total = await document_service.list_documents(
            collection_id=collection_id,
            status=status,
            limit=limit,
            offset=offset,
        )
        return DocumentListResponse(
            items=[DocumentResponse.model_validate(doc) for doc in documents],
            total=total,
        )
    except ServiceError as exc:
        raise _http_error(exc)


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: UUID,
    _: None = Depends(_require_context),
) -> DocumentResponse:
    try:
        document = await document_service.get_document(document_id)
        return DocumentResponse.model_validate(document)
    except ServiceError as exc:
        raise _http_error(exc)


@router.patch("/{document_id}", response_model=DocumentResponse)
async def update_document(
    document_id: UUID,
    data: DocumentUpdateRequest,
    _: None = Depends(_require_context),
) -> DocumentResponse:
    try:
        document = await document_service.update_document(document_id, data)
        return DocumentResponse.model_validate(document)
    except ServiceError as exc:
        raise _http_error(exc)


@router.post("/{document_id}/reindex", response_model=DocumentResponse)
async def reindex_document(
    document_id: UUID,
    _: None = Depends(_require_context),
) -> DocumentResponse:
    try:
        document = await document_service.reindex_document(document_id)
        return DocumentResponse.model_validate(document)
    except ServiceError as exc:
        raise _http_error(exc)


@router.patch("/{document_id}/status", response_model=DocumentResponse)
async def update_document_status(
    document_id: UUID,
    data: DocumentStatusUpdateRequest,
    _: None = Depends(_require_context),
) -> DocumentResponse:
    try:
        document = await document_service.update_status(document_id, data.status)
        return DocumentResponse.model_validate(document)
    except ServiceError as exc:
        raise _http_error(exc)


@router.delete("/{document_id}", status_code=204)
async def delete_document(
    document_id: UUID,
    _: None = Depends(_require_context),
) -> None:
    try:
        await document_service.delete_document(document_id)
    except ServiceError as exc:
        raise _http_error(exc)


def _http_error(exc: ServiceError):
    from fastapi import HTTPException

    return HTTPException(status_code=exc.status_code, detail={"code": exc.code, "message": exc.message})
