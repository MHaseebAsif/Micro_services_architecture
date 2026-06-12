from fastapi import APIRouter, Response
from fastapi.responses import JSONResponse

router = APIRouter(tags=["health"])


@router.get("/health")
async def health() -> dict:
    """Liveness — process is running (no dependency checks)."""
    return {"status": "ok", "service": "auth-service"}


@router.get("/ready")
async def ready() -> Response:
    """Readiness — DB, Redis, and RabbitMQ must be reachable."""
    from tortoise import Tortoise

    from configs.rabbitmq import rabbitmq_health_check
    from configs.redis import redis_health_check

    checks: dict[str, str] = {}
    ok = True

    try:
        conn = Tortoise.get_connection("default")
        await conn.execute_query("SELECT 1")
        checks["database"] = "ok"
    except Exception as exc:
        checks["database"] = str(exc)
        ok = False

    if await redis_health_check():
        checks["redis"] = "ok"
    else:
        checks["redis"] = "unavailable"
        ok = False

    if await rabbitmq_health_check():
        checks["rabbitmq"] = "ok"
    else:
        checks["rabbitmq"] = "unavailable"
        ok = False

    body = {"status": "ready" if ok else "not_ready", "service": "auth-service", "checks": checks}
    if ok:
        return JSONResponse(status_code=200, content=body)
    return JSONResponse(status_code=503, content=body)
