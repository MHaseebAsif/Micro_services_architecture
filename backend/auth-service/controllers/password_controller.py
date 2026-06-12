from fastapi import APIRouter, status

from schemas.password_schemas import (
    ForgotPasswordRequest,
    ForgotPasswordResponse,
    ResetPasswordRequest,
    ResetPasswordResponse,
)
from services.password_service import PasswordService
from shared.exceptions.base_exceptions import ServiceError

router = APIRouter(prefix="/api/v1/auth", tags=["password"])
password_service = PasswordService()


@router.post(
    "/forgot-password",
    response_model=ForgotPasswordResponse,
    status_code=status.HTTP_200_OK,
    summary="Request password reset",
)
async def forgot_password(data: ForgotPasswordRequest) -> ForgotPasswordResponse:
    """
    Forgot password flow:
    1. Rate limit by email (Redis)
    2. Generate secure reset token
    3. Store hashed token (PostgreSQL + Redis)
    4. Publish forgot.password event (always returns generic success)
    """
    return await password_service.forgot_password(data)


@router.post(
    "/reset-password",
    response_model=ResetPasswordResponse,
    status_code=status.HTTP_200_OK,
    summary="Reset password with token",
)
async def reset_password(data: ResetPasswordRequest) -> ResetPasswordResponse:
    """
    Reset password flow:
    1. Validate token hash + Redis cache
    2. Verify expiry
    3. Update password hash
    4. Invalidate all sessions + publish password.changed
    """
    try:
        return await password_service.reset_password(data)
    except ServiceError as exc:
        raise _http_error(exc)


def _http_error(exc: ServiceError):
    from fastapi import HTTPException

    return HTTPException(status_code=exc.status_code, detail={"code": exc.code, "message": exc.message})
