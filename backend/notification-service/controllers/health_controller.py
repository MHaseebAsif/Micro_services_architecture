from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
async def health() -> dict:
    return {"status": "ok", "service": "notification-service"}


@router.get("/ready")
async def ready() -> dict:
    from tortoise import Tortoise

    try:
        conn = Tortoise.get_connection("default")
        await conn.execute_query("SELECT 1")
        return {"status": "ready", "service": "notification-service"}
    except Exception as exc:
        return {"status": "not_ready", "service": "notification-service", "error": str(exc)}
