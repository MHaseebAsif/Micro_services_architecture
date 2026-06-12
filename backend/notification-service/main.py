from contextlib import asynccontextmanager

from fastapi import FastAPI
from tortoise.contrib.fastapi import register_tortoise

from configs.database import TORTOISE_ORM
from configs.rabbitmq import connect_rabbitmq, disconnect_rabbitmq
from configs.redis import connect_redis, disconnect_redis
from configs.settings import settings
from controllers.health_controller import router as health_router
from controllers.notification_controller import router as notification_router
from helpers.event_consumer import setup_event_consumers, stop_event_consumers


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_redis()
    await connect_rabbitmq()
    await setup_event_consumers()
    yield
    await stop_event_consumers()
    await disconnect_rabbitmq()
    await disconnect_redis()


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.include_router(health_router)
app.include_router(notification_router)

register_tortoise(
    app,
    config=TORTOISE_ORM,
    generate_schemas=True,
    add_exception_handlers=True,
)
