from fastapi import APIRouter

from schemas.healer_schemas import HealerStatusResponse, ManualHealResponse
from services.health_monitor import HealthMonitor
from shared.exceptions.base_exceptions import ServiceError

router = APIRouter(prefix="/api/v1/healer", tags=["healer"])
health_monitor = HealthMonitor()


@router.get("/status", response_model=HealerStatusResponse)
async def healer_status() -> HealerStatusResponse:
    return health_monitor.get_status()


@router.get("/services", response_model=HealerStatusResponse)
async def list_service_health() -> HealerStatusResponse:
    return health_monitor.get_status()


@router.post("/services/{service_name}/heal", response_model=ManualHealResponse)
async def manual_heal(service_name: str) -> ManualHealResponse:
    try:
        result = await health_monitor.manual_heal(service_name)
        return ManualHealResponse(**result)
    except ServiceError as exc:
        raise _http_error(exc)


def _http_error(exc: ServiceError):
    from fastapi import HTTPException

    return HTTPException(status_code=exc.status_code, detail={"code": exc.code, "message": exc.message})
