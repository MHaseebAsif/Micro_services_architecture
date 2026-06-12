from contextlib import asynccontextmanager

import asyncpg
from fastapi import FastAPI
from tortoise.contrib.fastapi import register_tortoise

from configs.database import TORTOISE_ORM
from configs.rabbitmq import connect_rabbitmq, disconnect_rabbitmq
from configs.redis import connect_redis, disconnect_redis
from configs.settings import settings
from controllers.ai_controller import router as ai_router
from controllers.health_controller import router as health_router
from helpers.db_migrate import apply_schema_patches
from helpers.event_consumer import register_handler, start_event_consumer, stop_event_consumer
from services.indexing_service import IndexingService

indexing_service = IndexingService()


async def ensure_pgvector_extension() -> None:
    dsn = settings.database_url.replace("postgres://", "postgresql://")
    conn = await asyncpg.connect(dsn)
    try:
        await conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
    finally:
        await conn.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await ensure_pgvector_extension()
    await apply_schema_patches()
    await connect_redis()
    await connect_rabbitmq()
    register_handler("document.index_requested", indexing_service.handle_index_requested)
    await start_event_consumer()
    yield
    await stop_event_consumer()
    await disconnect_rabbitmq()
    await disconnect_redis()


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.include_router(health_router)
app.include_router(ai_router)

register_tortoise(
    app,
    config=TORTOISE_ORM,
    generate_schemas=True,
    add_exception_handlers=True,
)
