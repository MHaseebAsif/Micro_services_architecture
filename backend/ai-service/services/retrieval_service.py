import time
from uuid import UUID

from configs.settings import settings
from helpers.document_client import DocumentClient
from helpers.openai_helper import create_embedding_vector
from helpers.vector_helper import cosine_similarity
from models.ai_models import Embedding, RetrievalLog
from schemas.ai_schemas import RetrievalResult, RetrieveResponse


class RetrievalService:
    def __init__(self) -> None:
        self.document_client = DocumentClient()

    async def retrieve(
        self,
        query: str,
        tenant_id: UUID,
        index_id: UUID | None = None,
        top_k: int | None = None,
    ) -> RetrieveResponse:
        start = time.perf_counter()
        limit = top_k or settings.default_top_k

        enabled_document_ids = await self.document_client.get_enabled_document_ids(tenant_id)
        if not enabled_document_ids:
            latency_ms = int((time.perf_counter() - start) * 1000)
            await RetrievalLog.create(
                tenant_id=tenant_id,
                query_text=query,
                result_count=0,
                latency_ms=latency_ms,
            )
            return RetrieveResponse(query=query, results=[], latency_ms=latency_ms)

        filters: dict = {"tenant_id": tenant_id}
        if index_id:
            filters["index_id"] = index_id

        embeddings = await Embedding.filter(**filters).all()
        embeddings = [item for item in embeddings if item.document_id in enabled_document_ids]
        query_vector = await create_embedding_vector(query, settings.default_embedding_dimensions)

        scored: list[tuple[Embedding, float]] = []
        for embedding in embeddings:
            score = cosine_similarity(query_vector, embedding.vector)
            scored.append((embedding, score))

        scored.sort(key=lambda item: item[1], reverse=True)
        top_results = scored[:limit]

        results = [
            RetrievalResult(
                document_id=item.document_id,
                chunk_id=item.chunk_id,
                score=round(score, 6),
                embedding_id=item.id,
                text=item.chunk_text,
            )
            for item, score in top_results
        ]

        latency_ms = int((time.perf_counter() - start) * 1000)

        await RetrievalLog.create(
            tenant_id=tenant_id,
            query_text=query,
            result_count=len(results),
            latency_ms=latency_ms,
        )

        return RetrieveResponse(query=query, results=results, latency_ms=latency_ms)
