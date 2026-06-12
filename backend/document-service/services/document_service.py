import json
from datetime import datetime
from uuid import UUID, uuid4

from configs.redis import get_redis
from helpers.event_publisher import publish_event
from helpers.request_context import get_tenant_id, get_user_id
from helpers.storage_helper import generate_presigned_upload_url, generate_storage_key
from helpers.text_helper import chunk_text, estimate_token_count, extract_text
from models.document_models import ChunkMetadata, Collection, Document, DocumentStatus, DocumentVersion
from schemas.document_schemas import DocumentUpdateRequest, DocumentUploadRequest
from services.indexing_service import IndexingService
from shared.constants.redis_keys import doc_meta
from shared.events.document_events import DocumentDeletedEvent, DocumentParsedEvent, DocumentUploadedEvent
from shared.exceptions.base_exceptions import NotFoundError, ValidationError

DOC_META_TTL = 300


class DocumentService:
    def __init__(self) -> None:
        self.indexing_service = IndexingService()

    async def create_upload(self, data: DocumentUploadRequest) -> tuple[Document, dict]:
        tenant_id = get_tenant_id()
        user_id = get_user_id()

        if data.collection_id is not None:
            collection = await Collection.get_or_none(id=data.collection_id, tenant_id=tenant_id)
            if collection is None:
                raise NotFoundError("Collection not found")

        document_id = uuid4()
        storage_key = generate_storage_key(tenant_id, document_id, data.filename)
        document = await Document.create(
            id=document_id,
            tenant_id=tenant_id,
            collection_id=data.collection_id,
            title=data.title,
            filename=data.filename,
            mime_type=data.mime_type,
            storage_key=storage_key,
            status=DocumentStatus.PENDING,
            enabled=True,
            file_size=data.file_size,
            uploaded_by=user_id,
        )
        await DocumentVersion.create(
            id=uuid4(),
            document=document,
            version_number=1,
            storage_key=storage_key,
        )

        presigned = generate_presigned_upload_url(storage_key, data.mime_type)
        await publish_event(
            "document.uploaded",
            DocumentUploadedEvent(
                document_id=document.id,
                storage_key=storage_key,
                mime_type=data.mime_type,
                tenant_id=tenant_id,
            ),
        )
        return document, presigned

    async def upload_and_process(
        self,
        *,
        title: str,
        filename: str,
        mime_type: str,
        content: bytes,
        collection_id: UUID | None = None,
    ) -> Document:
        tenant_id = get_tenant_id()
        user_id = get_user_id()

        if collection_id is not None:
            collection = await Collection.get_or_none(id=collection_id, tenant_id=tenant_id)
            if collection is None:
                raise NotFoundError("Collection not found")

        try:
            text = extract_text(content, mime_type, filename)
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc

        pieces = chunk_text(text)
        if not pieces:
            raise ValidationError("Document is empty or could not be parsed")

        document_id = uuid4()
        storage_key = generate_storage_key(tenant_id, document_id, filename)
        document = await Document.create(
            id=document_id,
            tenant_id=tenant_id,
            collection_id=collection_id,
            title=title,
            filename=filename,
            mime_type=mime_type,
            storage_key=storage_key,
            status=DocumentStatus.PENDING,
            enabled=True,
            file_size=len(content),
            uploaded_by=user_id,
        )
        await DocumentVersion.create(
            id=uuid4(),
            document=document,
            version_number=1,
            storage_key=storage_key,
        )

        for index, piece in enumerate(pieces):
            await ChunkMetadata.create(
                id=uuid4(),
                document=document,
                chunk_index=index,
                text_preview=piece,
                token_count=estimate_token_count(piece),
            )

        document.status = DocumentStatus.PARSED
        await document.save()

        await publish_event(
            "document.uploaded",
            DocumentUploadedEvent(
                document_id=document.id,
                storage_key=storage_key,
                mime_type=mime_type,
                tenant_id=tenant_id,
            ),
        )
        await publish_event(
            "document.parsed",
            DocumentParsedEvent(
                document_id=document.id,
                collection_id=document.collection_id,
                chunk_count=len(pieces),
                tenant_id=tenant_id,
            ),
        )

        try:
            await self.indexing_service.index_synchronously(document)
        except ValidationError:
            await self._rollback_upload(document.id)
            raise

        return document

    async def _rollback_upload(self, document_id: UUID) -> None:
        await ChunkMetadata.filter(document_id=document_id).delete()
        await DocumentVersion.filter(document_id=document_id).delete()
        await Document.filter(id=document_id).delete()
        redis = get_redis()
        await redis.delete(doc_meta(str(document_id)))

    async def reindex_document(self, document_id: UUID) -> Document:
        tenant_id = get_tenant_id()
        document = await Document.get_or_none(id=document_id, tenant_id=tenant_id)
        if document is None:
            raise NotFoundError("Document not found")

        chunk_count = await ChunkMetadata.filter(document_id=document.id).count()
        if chunk_count == 0:
            raise ValidationError("Document has no chunks to index")

        document.status = DocumentStatus.PARSED
        await document.save()

        redis = get_redis()
        await redis.delete(doc_meta(str(document_id)))

        try:
            await self.indexing_service.index_synchronously(document)
        except ValidationError:
            document.status = DocumentStatus.FAILED
            await document.save()
            raise

        return document

    async def list_documents(
        self,
        collection_id: UUID | None = None,
        status: DocumentStatus | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[Document], int]:
        tenant_id = get_tenant_id()
        query = Document.filter(tenant_id=tenant_id)
        if collection_id is not None:
            query = query.filter(collection_id=collection_id)
        if status is not None:
            query = query.filter(status=status)

        total = await query.count()
        documents = await query.order_by("-created_at").offset(offset).limit(limit)
        return documents, total

    async def get_enabled_document_ids(self, tenant_id: UUID) -> list[UUID]:
        return await Document.filter(
            tenant_id=tenant_id,
            enabled=True,
            status=DocumentStatus.INDEXED,
        ).values_list("id", flat=True)

    async def get_document(self, document_id: UUID) -> Document:
        tenant_id = get_tenant_id()
        redis = get_redis()
        cache_key = doc_meta(str(document_id))

        cached = await redis.get(cache_key)
        if cached:
            payload = json.loads(cached)
            if payload.get("tenant_id") == str(tenant_id):
                return await Document.get(id=document_id, tenant_id=tenant_id)

        document = await Document.get_or_none(id=document_id, tenant_id=tenant_id)
        if document is None:
            raise NotFoundError("Document not found")

        await redis.setex(
            cache_key,
            DOC_META_TTL,
            json.dumps(
                {
                    "tenant_id": str(document.tenant_id),
                    "status": document.status.value,
                    "enabled": document.enabled,
                }
            ),
        )
        return document

    async def update_document(self, document_id: UUID, data: DocumentUpdateRequest) -> Document:
        tenant_id = get_tenant_id()
        document = await Document.get_or_none(id=document_id, tenant_id=tenant_id)
        if document is None:
            raise NotFoundError("Document not found")

        if data.title is not None:
            document.title = data.title
        if data.enabled is not None:
            document.enabled = data.enabled

        await document.save()
        redis = get_redis()
        await redis.delete(doc_meta(str(document_id)))
        return document

    async def delete_document(self, document_id: UUID) -> None:
        tenant_id = get_tenant_id()
        document = await Document.get_or_none(id=document_id, tenant_id=tenant_id)
        if document is None:
            raise NotFoundError("Document not found")

        await document.delete()
        redis = get_redis()
        await redis.delete(doc_meta(str(document_id)))

        await publish_event(
            "document.deleted",
            DocumentDeletedEvent(
                document_id=document_id,
                deleted_at=datetime.utcnow().isoformat(),
                tenant_id=tenant_id,
            ),
        )

    async def update_status(self, document_id: UUID, status: DocumentStatus) -> Document:
        tenant_id = get_tenant_id()
        document = await Document.get_or_none(id=document_id, tenant_id=tenant_id)
        if document is None:
            raise NotFoundError("Document not found")

        if status == DocumentStatus.PARSED and document.status != DocumentStatus.PENDING:
            raise ValidationError("Only pending documents can be marked as parsed")

        document.status = status
        await document.save()

        redis = get_redis()
        await redis.delete(doc_meta(str(document_id)))

        if status == DocumentStatus.PARSED:
            chunk_count = await ChunkMetadata.filter(document_id=document.id).count()
            await publish_event(
                "document.parsed",
                DocumentParsedEvent(
                    document_id=document.id,
                    collection_id=document.collection_id,
                    chunk_count=chunk_count,
                    tenant_id=tenant_id,
                ),
            )
            await self.indexing_service.request_indexing(document)

        return document
