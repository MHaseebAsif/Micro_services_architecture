import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from tortoise.contrib.fastapi import register_tortoise

from configs.database import TORTOISE_ORM
from configs.rabbitmq import connect_rabbitmq, disconnect_rabbitmq
from configs.redis import connect_redis, disconnect_redis
from configs.settings import settings
from controllers.collection_controller import router as collection_router
from controllers.document_controller import router as document_router
from controllers.health_controller import router as health_router
from helpers.db_migrate import apply_schema_patches
from helpers.event_consumer import start_event_consumer

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_redis()
    await connect_rabbitmq()
    await apply_schema_patches()
    consumer_task = asyncio.create_task(start_event_consumer())
    logger.info("Document service event consumer started")
    yield
    consumer_task.cancel()
    try:
        await consumer_task
    except asyncio.CancelledError:
        pass
    await disconnect_rabbitmq()
    await disconnect_redis()


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.include_router(health_router)
app.include_router(document_router)
app.include_router(collection_router)

register_tortoise(
    app,
    config=TORTOISE_ORM,
    generate_schemas=True,
    add_exception_handlers=True,
)
