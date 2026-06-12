from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
async def health() -> dict:
    return {"status": "ok", "service": "compromiser-service"}


@router.get("/ready")
async def ready() -> dict:
    from configs.redis import get_redis

    try:
        await get_redis().ping()
        return {"status": "ready", "service": "compromiser-service"}
    except Exception as exc:
        from fastapi.responses import JSONResponse

        return JSONResponse(
            status_code=503,
            content={"status": "not_ready", "service": "compromiser-service", "error": str(exc)},
        )
