from contextlib import asynccontextmanager

from fastapi import FastAPI

from configs.redis import connect_redis, disconnect_redis
from configs.settings import settings
from controllers.compromiser_controller import router as compromiser_router
from controllers.health_controller import router as health_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_redis()
    yield
    await disconnect_redis()


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.include_router(health_router)
app.include_router(compromiser_router)
