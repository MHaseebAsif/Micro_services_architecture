from fastapi import APIRouter, Request, status

from schemas.signup_schemas import SignupRequest, SignupResponse
from services.signup_service import SignupService
from shared.exceptions.base_exceptions import ServiceError

router = APIRouter(prefix="/api/v1/auth", tags=["signup"])
signup_service = SignupService()


@router.post(
    "/signup",
    response_model=SignupResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user account",
)
async def signup(data: SignupRequest, request: Request) -> SignupResponse:
    """
    Signup flow:
    1. Validate input (name, email, password)
    2. Check for existing user
    3. Hash password and create user
    4. Generate and store OTP (PostgreSQL + Redis)
    5. Publish RabbitMQ events for user-service and notification-service
    6. Return success response (no tokens until email is verified)
    """
    try:
        return await signup_service.signup(data)
    except ServiceError as exc:
        raise _http_error(exc)


def _http_error(exc: ServiceError):
    from fastapi import HTTPException

    return HTTPException(status_code=exc.status_code, detail={"code": exc.code, "message": exc.message})
