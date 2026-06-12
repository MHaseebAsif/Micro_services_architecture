from uuid import UUID

from fastapi import APIRouter, Depends, Header, Query

from helpers.request_context import require_context
from schemas.collection_schemas import (
    CollectionCreateRequest,
    CollectionListResponse,
    CollectionResponse,
    CollectionUpdateRequest,
)
from services.collection_service import CollectionService
from shared.exceptions.base_exceptions import ServiceError

router = APIRouter(prefix="/api/v1/collections", tags=["collections"])
collection_service = CollectionService()


async def _require_context(
    x_tenant_id: UUID = Header(...),
    x_user_id: UUID = Header(...),
) -> None:
    require_context(x_tenant_id, x_user_id)


@router.post("", response_model=CollectionResponse, status_code=201)
async def create_collection(
    data: CollectionCreateRequest,
    _: None = Depends(_require_context),
) -> CollectionResponse:
    try:
        collection = await collection_service.create_collection(data)
        return CollectionResponse.model_validate(collection)
    except ServiceError as exc:
        raise _http_error(exc)


@router.get("", response_model=CollectionListResponse)
async def list_collections(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    _: None = Depends(_require_context),
) -> CollectionListResponse:
    try:
        collections, total = await collection_service.list_collections(limit=limit, offset=offset)
        return CollectionListResponse(
            items=[CollectionResponse.model_validate(item) for item in collections],
            total=total,
        )
    except ServiceError as exc:
        raise _http_error(exc)


@router.get("/{collection_id}", response_model=CollectionResponse)
async def get_collection(
    collection_id: UUID,
    _: None = Depends(_require_context),
) -> CollectionResponse:
    try:
        collection = await collection_service.get_collection(collection_id)
        return CollectionResponse.model_validate(collection)
    except ServiceError as exc:
        raise _http_error(exc)


@router.patch("/{collection_id}", response_model=CollectionResponse)
async def update_collection(
    collection_id: UUID,
    data: CollectionUpdateRequest,
    _: None = Depends(_require_context),
) -> CollectionResponse:
    try:
        collection = await collection_service.update_collection(collection_id, data)
        return CollectionResponse.model_validate(collection)
    except ServiceError as exc:
        raise _http_error(exc)


@router.delete("/{collection_id}", status_code=204)
async def delete_collection(
    collection_id: UUID,
    _: None = Depends(_require_context),
) -> None:
    try:
        await collection_service.delete_collection(collection_id)
    except ServiceError as exc:
        raise _http_error(exc)


def _http_error(exc: ServiceError):
    from fastapi import HTTPException

    return HTTPException(status_code=exc.status_code, detail={"code": exc.code, "message": exc.message})
