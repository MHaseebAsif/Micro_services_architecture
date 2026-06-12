from fastapi import APIRouter

from schemas.compromiser_schemas import (
    CompromiseRequest,
    CompromiseResponse,
    RestoreResponse,
    ServicesListResponse,
)
from services.compromise_service import CompromiseService
from shared.exceptions.base_exceptions import ServiceError

router = APIRouter(prefix="/api/v1/compromiser", tags=["compromiser"])
service = CompromiseService()


@router.get("/services", response_model=ServicesListResponse)
async def list_services() -> ServicesListResponse:
    try:
        items = await service.list_services()
        return ServicesListResponse(items=items, total=len(items))
    except ServiceError as exc:
        raise _http_error(exc)


@router.post("/services/{service_name}/compromise", response_model=CompromiseResponse)
async def compromise_target(
    service_name: str,
    data: CompromiseRequest,
) -> CompromiseResponse:
    try:
        result = await service.compromise(service_name, data.mode)
        return CompromiseResponse(**result)
    except ServiceError as exc:
        raise _http_error(exc)


@router.post("/services/{service_name}/restore", response_model=RestoreResponse)
async def restore_target(service_name: str) -> RestoreResponse:
    try:
        result = await service.restore(service_name)
        return RestoreResponse(**result)
    except ServiceError as exc:
        raise _http_error(exc)


def _http_error(exc: ServiceError):
    from fastapi import HTTPException

    return HTTPException(status_code=exc.status_code, detail={"code": exc.code, "message": exc.message})
