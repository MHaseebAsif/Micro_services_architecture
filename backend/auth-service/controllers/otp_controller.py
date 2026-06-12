from fastapi import APIRouter, status

from schemas.otp_schemas import (
    ResendOtpRequest,
    ResendOtpResponse,
    VerifyOtpRequest,
    VerifyOtpResponse,
)
from services.otp_service import OtpService
from shared.exceptions.base_exceptions import ServiceError

router = APIRouter(prefix="/api/v1/auth", tags=["otp"])
otp_service = OtpService()


@router.post(
    "/verify-otp",
    response_model=VerifyOtpResponse,
    status_code=status.HTTP_200_OK,
    summary="Verify email OTP",
)
async def verify_otp(data: VerifyOtpRequest) -> VerifyOtpResponse:
    """
    Verify signup email OTP with:
    - Expiry enforcement
    - Retry limits (DB + Redis)
    - Single-use OTP invalidation
    """
    try:
        return await otp_service.verify_email_otp(data)
    except ServiceError as exc:
        raise _http_error(exc)


@router.post(
    "/resend-otp",
    response_model=ResendOtpResponse,
    status_code=status.HTTP_200_OK,
    summary="Resend OTP to email",
)
async def resend_otp(data: ResendOtpRequest) -> ResendOtpResponse:
    """
    Resend OTP with Redis-backed cooldown to prevent abuse.
    Invalidates any previous active OTP for the same purpose.
    """
    try:
        return await otp_service.resend_otp(data)
    except ServiceError as exc:
        raise _http_error(exc)


def _http_error(exc: ServiceError):
    from fastapi import HTTPException

    return HTTPException(status_code=exc.status_code, detail={"code": exc.code, "message": exc.message})
