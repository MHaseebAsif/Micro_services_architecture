from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from tortoise.contrib.fastapi import register_tortoise

from configs.database import TORTOISE_ORM
from configs.rabbitmq import connect_rabbitmq, disconnect_rabbitmq
from configs.redis import connect_redis, disconnect_redis
from configs.settings import settings
from controllers.auth_controller import router as auth_router
from controllers.health_controller import router as health_router
from controllers.login_controller import router as login_router
from controllers.otp_controller import router as otp_router
from controllers.password_controller import router as password_router
from controllers.rbac_controller import router as rbac_router
from controllers.signup_controller import router as signup_router
from helpers.event_consumer import register_handler, start_event_consumers, stop_event_consumers
from helpers.security_middleware import register_security_middleware
from helpers.seed_rbac import seed_rbac_if_empty
from services.event_handler_service import EventHandlerService
from shared.exceptions.base_exceptions import ServiceError

event_handler = EventHandlerService()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await seed_rbac_if_empty()
    await connect_redis()
    await connect_rabbitmq()

    register_handler("user.created", event_handler.handle_user_created)
    register_handler("user.verified", event_handler.handle_user_verified)
    register_handler("forgot.password", event_handler.handle_forgot_password)
    register_handler("password.changed", event_handler.handle_password_changed)
    await start_event_consumers()

    yield

    await stop_event_consumers()
    await disconnect_rabbitmq()
    await disconnect_redis()


app = FastAPI(title=settings.app_name, lifespan=lifespan)

register_security_middleware(app, trust_proxy=True)


@app.exception_handler(ServiceError)
async def service_error_handler(_request: Request, exc: ServiceError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": {"code": exc.code, "message": exc.message}},
    )


app.include_router(health_router)
app.include_router(signup_router)
app.include_router(otp_router)
app.include_router(login_router)
app.include_router(password_router)
app.include_router(auth_router)
app.include_router(rbac_router)

register_tortoise(
    app,
    config=TORTOISE_ORM,
    generate_schemas=settings.db_generate_schemas,
    add_exception_handlers=True,
)
