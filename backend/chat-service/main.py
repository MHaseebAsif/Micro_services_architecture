from contextlib import asynccontextmanager

from fastapi import FastAPI
from tortoise.contrib.fastapi import register_tortoise

from configs.database import TORTOISE_ORM
from configs.rabbitmq import connect_rabbitmq, disconnect_rabbitmq
from configs.redis import connect_redis, disconnect_redis
from configs.settings import settings
from controllers.chat_controller import router as chat_router
from controllers.health_controller import router as health_router
from helpers.event_consumer import register_handler, start_event_consumer, stop_event_consumer
from services.chat_service import ChatService

chat_service = ChatService()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_redis()
    await connect_rabbitmq()
    register_handler("document.deleted", chat_service.handle_document_deleted)
    yield
    await stop_event_consumer()
    await disconnect_rabbitmq()
    await disconnect_redis()


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.include_router(health_router)
app.include_router(chat_router)

register_tortoise(
    app,
    config=TORTOISE_ORM,
    generate_schemas=True,
    add_exception_handlers=True,
)


@app.on_event("startup")
async def on_startup() -> None:
    await start_event_consumer()
