from fastapi import APIRouter, Request, status

from schemas.login_schemas import LoginRequest, LoginResponse
from services.login_service import LoginService
from shared.exceptions.base_exceptions import ServiceError

router = APIRouter(prefix="/api/v1/auth", tags=["login"])
login_service = LoginService()


@router.post(
    "/login",
    response_model=LoginResponse,
    status_code=status.HTTP_200_OK,
    summary="Login with email and password",
)
async def login(data: LoginRequest, request: Request) -> LoginResponse:
    """
    Login flow:
    1. Rate limit check (Redis)
    2. Email + password verification
    3. Verified user check
    4. JWT access token + opaque refresh token generation
    """
    try:
        return await login_service.login(
            data,
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("User-Agent"),
        )
    except ServiceError as exc:
        raise _http_error(exc)


def _http_error(exc: ServiceError):
    from fastapi import HTTPException

    return HTTPException(status_code=exc.status_code, detail={"code": exc.code, "message": exc.message})
