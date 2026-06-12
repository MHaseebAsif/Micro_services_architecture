from uuid import UUID

from configs.settings import settings
from helpers.document_client import DocumentClient
from helpers.event_publisher import publish_event
from helpers.request_context import set_request_context
from services.embedding_service import EmbeddingService
from models.ai_models import Embedding, IndexJob, IndexJobStatus
from shared.events.document_events import (
    DocumentIndexCompletedEvent,
    DocumentIndexFailedEvent,
    DocumentIndexRequestedEvent,
)


class IndexingService:
    def __init__(self) -> None:
        self.embedding_service = EmbeddingService()

    async def handle_index_requested(self, payload: dict) -> IndexJob:
        event = DocumentIndexRequestedEvent.model_validate(payload)
        if event.tenant_id:
            set_request_context(event.tenant_id)

        job = await IndexJob.create(
            document_id=event.document_id,
            tenant_id=event.tenant_id,
            status=IndexJobStatus.PENDING,
            chunk_count=len(event.chunk_ids),
        )

        try:
            await Embedding.filter(
                document_id=event.document_id,
                tenant_id=event.tenant_id,
            ).delete()

            index = await self.embedding_service.get_or_create_index(
                tenant_id=event.tenant_id,
                embedding_model=event.embedding_model,
            )

            for chunk_id in event.chunk_ids:
                chunk_key = str(chunk_id)
                text = event.chunk_texts.get(chunk_key) or event.chunk_texts.get(chunk_id)
                if not text:
                    text = f"{event.document_id}:{chunk_id}"
                await self.embedding_service.generate_and_store(
                    text=text,
                    tenant_id=event.tenant_id,
                    document_id=event.document_id,
                    chunk_id=chunk_id,
                    index_id=index.id,
                    embedding_model=event.embedding_model,
                )

            job.status = IndexJobStatus.COMPLETED
            await job.save()

            await publish_event(
                "document.index_completed",
                DocumentIndexCompletedEvent(
                    tenant_id=event.tenant_id,
                    document_id=event.document_id,
                    index_id=index.id,
                    chunk_count=len(event.chunk_ids),
                ),
            )
        except Exception as exc:
            job.status = IndexJobStatus.FAILED
            job.error_message = str(exc)
            await job.save()

            await publish_event(
                "document.index_failed",
                DocumentIndexFailedEvent(
                    tenant_id=event.tenant_id,
                    document_id=event.document_id,
                    error_code="INDEXING_ERROR",
                    retryable=True,
                ),
            )

        return job

    async def trigger_index(
        self,
        document_id: UUID,
        tenant_id: UUID,
        chunk_ids: list[UUID],
        chunk_texts: dict[str, str] | None = None,
        embedding_model: str | None = None,
    ) -> IndexJob:
        event = DocumentIndexRequestedEvent(
            tenant_id=tenant_id,
            document_id=document_id,
            chunk_ids=chunk_ids,
            chunk_texts=chunk_texts or {},
            embedding_model=embedding_model or settings.default_embedding_model,
        )
        return await self.handle_index_requested(event.model_dump(mode="json"))
