import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from tortoise.contrib.fastapi import register_tortoise

from configs.database import TORTOISE_ORM
from configs.rabbitmq import connect_rabbitmq, disconnect_rabbitmq
from configs.redis import connect_redis, disconnect_redis
from configs.settings import settings
from controllers.health_controller import router as health_router
from controllers.tenant_controller import router as tenant_router
from controllers.user_controller import router as user_router
from services.event_consumer_service import EventConsumerService


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_redis()
    await connect_rabbitmq()
    consumer_service = EventConsumerService()
    consumer_task = asyncio.create_task(consumer_service.start())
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
app.include_router(user_router)
app.include_router(tenant_router)

register_tortoise(
    app,
    config=TORTOISE_ORM,
    generate_schemas=True,
    add_exception_handlers=True,
)
