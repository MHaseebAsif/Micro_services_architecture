from uuid import UUID

from configs.settings import settings
from helpers.openai_helper import create_embedding_vector
from models.ai_models import Embedding, VectorIndex
from shared.exceptions.base_exceptions import NotFoundError


class EmbeddingService:
    async def get_or_create_index(
        self,
        tenant_id: UUID,
        embedding_model: str | None = None,
        index_id: UUID | None = None,
    ) -> VectorIndex:
        if index_id:
            index = await VectorIndex.get_or_none(id=index_id, tenant_id=tenant_id)
            if index is None:
                raise NotFoundError("Vector index not found")
            return index

        model_name = embedding_model or settings.default_embedding_model
        indexes = await VectorIndex.filter(
            tenant_id=tenant_id,
            embedding_model=model_name,
        ).order_by("id")
        if indexes:
            return indexes[0]

        return await VectorIndex.create(
            tenant_id=tenant_id,
            name=f"default-{model_name}",
            embedding_model=model_name,
            dimensions=settings.default_embedding_dimensions,
        )

    async def generate_and_store(
        self,
        text: str,
        tenant_id: UUID,
        document_id: UUID,
        chunk_id: UUID,
        index_id: UUID | None = None,
        embedding_model: str | None = None,
    ) -> Embedding:
        index = await self.get_or_create_index(tenant_id, embedding_model, index_id)
        vector = await create_embedding_vector(text, index.dimensions)
        return await Embedding.create(
            tenant_id=tenant_id,
            document_id=document_id,
            chunk_id=chunk_id,
            index=index,
            vector=vector,
            chunk_text=text,
        )
