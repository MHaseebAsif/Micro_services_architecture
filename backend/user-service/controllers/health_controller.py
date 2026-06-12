from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
async def health() -> dict:
    return {"status": "ok", "service": "user-service"}


@router.get("/ready")
async def ready() -> dict:
    from tortoise import Tortoise

    try:
        conn = Tortoise.get_connection("default")
        await conn.execute_query("SELECT 1")
        return {"status": "ready", "service": "user-service"}
    except Exception as exc:
        return {"status": "not_ready", "service": "user-service", "error": str(exc)}
