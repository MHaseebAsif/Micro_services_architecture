import logging
from uuid import UUID

import httpx

from configs.settings import settings
from models.document_models import ChunkMetadata, Document, DocumentStatus
from shared.events.document_events import DocumentIndexRequestedEvent
from shared.exceptions.base_exceptions import ValidationError

logger = logging.getLogger(__name__)


class IndexingService:
    async def _chunk_payload(self, document: Document) -> tuple[list[UUID], dict[str, str]]:
        if document.status != DocumentStatus.PARSED:
            raise ValidationError("Document must be parsed before indexing")

        chunks = await ChunkMetadata.filter(document_id=document.id).order_by("chunk_index").all()
        if not chunks:
            raise ValidationError("Document has no text chunks to index")

        chunk_ids = [chunk.id for chunk in chunks]
        chunk_texts = {str(chunk.id): chunk.text_preview for chunk in chunks}
        return chunk_ids, chunk_texts

    async def index_synchronously(self, document: Document) -> None:
        """Create embeddings via AI service and fail fast if indexing does not succeed."""
        chunk_ids, chunk_texts = await self._chunk_payload(document)
        url = f"{settings.ai_service_url.rstrip('/')}/api/v1/ai/index"

        try:
            async with httpx.AsyncClient(timeout=settings.indexing_timeout_seconds) as client:
                response = await client.post(
                    url,
                    json={
                        "document_id": str(document.id),
                        "tenant_id": str(document.tenant_id),
                        "chunk_ids": [str(chunk_id) for chunk_id in chunk_ids],
                        "chunk_texts": chunk_texts,
                    },
                )
                response.raise_for_status()
                payload = response.json()
        except httpx.HTTPError as exc:
            logger.exception("AI indexing request failed for document %s", document.id)
            raise ValidationError(f"Could not create embeddings: {exc}") from exc

        if payload.get("status") != "completed":
            raise ValidationError("Could not create embeddings for this document")

        document.status = DocumentStatus.INDEXED
        await document.save()

    async def request_indexing(self, document: Document) -> None:
        """Async indexing via RabbitMQ — used only when fire-and-forget is acceptable."""
        chunk_ids, chunk_texts = await self._chunk_payload(document)
        from helpers.event_publisher import publish_event

        await publish_event(
            "document.index_requested",
            DocumentIndexRequestedEvent(
                document_id=document.id,
                chunk_ids=chunk_ids,
                chunk_texts=chunk_texts,
                tenant_id=document.tenant_id,
            ),
        )
