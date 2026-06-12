from fastapi import APIRouter, Header

from helpers.request_context import clear_request_context, set_request_context
from schemas.ai_schemas import (
    EmbedRequest,
    EmbedResponse,
    IndexRequest,
    IndexResponse,
    RetrieveRequest,
    RetrieveResponse,
)
from services.embedding_service import EmbeddingService
from services.indexing_service import IndexingService
from services.retrieval_service import RetrievalService
from models.ai_models import IndexJobStatus
from shared.exceptions.base_exceptions import ServiceError

router = APIRouter(prefix="/api/v1/ai", tags=["ai"])
embedding_service = EmbeddingService()
indexing_service = IndexingService()
retrieval_service = RetrievalService()


@router.post("/embed", response_model=EmbedResponse)
async def embed(
    data: EmbedRequest,
    x_tenant_id: str | None = Header(default=None),
) -> EmbedResponse:
    try:
        tenant_id = data.tenant_id
        set_request_context(tenant_id)
        embedding = await embedding_service.generate_and_store(
            text=data.text,
            tenant_id=tenant_id,
            document_id=data.document_id,
            chunk_id=data.chunk_id,
            index_id=data.index_id,
            embedding_model=data.embedding_model,
        )
        return EmbedResponse(embedding_id=embedding.id, dimensions=len(embedding.vector))
    except ServiceError as exc:
        raise _http_error(exc)
    finally:
        clear_request_context()


@router.post("/retrieve", response_model=RetrieveResponse)
async def retrieve(
    data: RetrieveRequest,
    x_tenant_id: str | None = Header(default=None),
) -> RetrieveResponse:
    try:
        set_request_context(data.tenant_id)
        return await retrieval_service.retrieve(
            query=data.query,
            tenant_id=data.tenant_id,
            index_id=data.index_id,
            top_k=data.top_k,
        )
    except ServiceError as exc:
        raise _http_error(exc)
    finally:
        clear_request_context()


@router.post("/index", response_model=IndexResponse)
async def index_document(
    data: IndexRequest,
    x_tenant_id: str | None = Header(default=None),
) -> IndexResponse:
    try:
        set_request_context(data.tenant_id)
        job = await indexing_service.trigger_index(
            document_id=data.document_id,
            tenant_id=data.tenant_id,
            chunk_ids=data.chunk_ids,
            chunk_texts=data.chunk_texts,
            embedding_model=data.embedding_model,
        )
        if job.status != IndexJobStatus.COMPLETED:
            raise ServiceError(
                message=job.error_message or "Indexing failed",
                code="INDEXING_ERROR",
                status_code=502,
            )
        return IndexResponse(job_id=job.id, status=job.status, chunk_count=job.chunk_count)
    except ServiceError as exc:
        raise _http_error(exc)
    finally:
        clear_request_context()


def _http_error(exc: ServiceError):
    from fastapi import HTTPException

    return HTTPException(status_code=exc.status_code, detail={"code": exc.code, "message": exc.message})
