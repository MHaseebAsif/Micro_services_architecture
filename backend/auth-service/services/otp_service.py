from datetime import UTC, datetime
from uuid import UUID

from configs.settings import settings
from helpers.event_publisher import publish_event, publish_events
from helpers.otp_helper import OtpHelper
from helpers.rate_limit_helper import RateLimitHelper
from models.otp_models import OtpPurpose, OtpVerification
from models.user_models import User
from schemas.otp_schemas import (
    ResendOtpRequest,
    ResendOtpResponse,
    VerifyOtpRequest,
    VerifyOtpResponse,
)
from services.signup_service import SignupService
from shared.constants.redis_keys import otp_resend_rate_limit
from shared.events.auth_events import LegacyUserVerifiedEvent, OtpSentEvent, UserVerifiedEvent
from shared.exceptions.base_exceptions import (
    ConflictError,
    NotFoundError,
    ValidationError,
)


class OtpService:
    def __init__(self) -> None:
        self.otp_helper = OtpHelper()
        self.signup_service = SignupService()
        self.rate_limiter = RateLimitHelper()

    async def verify_email_otp(self, data: VerifyOtpRequest) -> VerifyOtpResponse:
        email = data.email.lower()
        user = await User.get_or_none(email=email, deleted_at__isnull=True)
        if not user:
            raise NotFoundError("No account found for this email")

        if user.is_verified:
            raise ConflictError("Email is already verified")

        record = await self._get_active_otp(email, OtpPurpose.SIGNUP)
        if not record:
            raise ValidationError("No active OTP found. Please request a new one.")

        if self._is_expired(record):
            raise ValidationError("OTP has expired. Please request a new one.")

        if await self._is_attempts_exceeded(record):
            raise ValidationError("Maximum OTP attempts exceeded. Please request a new one.")

        ttl = self.otp_helper.expires_in_seconds(record.expires_at)
        if not self.otp_helper.verify_code(data.otp, record.code_hash):
            await self._record_failed_attempt(record, ttl)
            remaining = record.max_attempts - record.attempts
            raise ValidationError(
                f"Invalid OTP. {max(remaining, 0)} attempt(s) remaining.",
                code="INVALID_OTP",
            )

        now = datetime.now(UTC)
        record.is_used = True
        record.used_at = now
        await record.save()

        user.is_verified = True
        user.email_verified_at = now
        await user.save()

        await self.otp_helper.clear_otp_cache(email, OtpPurpose.SIGNUP, record.id)

        await publish_events([
            (
                "user.verified",
                UserVerifiedEvent(
                    user_id=user.id,
                    email=user.email,
                    tenant_id=user.default_tenant_id,
                ),
            ),
            (
                "auth.user_verified",
                LegacyUserVerifiedEvent(
                    user_id=user.id,
                    email=user.email,
                    tenant_id=user.default_tenant_id,
                ),
            ),
        ])

        return VerifyOtpResponse(
            user_id=user.id,
            email=user.email,
            is_verified=True,
        )

    async def resend_otp(self, data: ResendOtpRequest) -> ResendOtpResponse:
        email = data.email.lower()

        if not await self.rate_limiter.is_allowed(
            otp_resend_rate_limit(email),
            settings.otp_resend_rate_limit,
            settings.otp_resend_rate_window_seconds,
        ):
            raise ValidationError(
                "OTP resend limit exceeded. Try again later.",
                code="OTP_RESEND_RATE_LIMITED",
            )

        if await self.otp_helper.check_resend_cooldown(email, data.purpose):
            retry_after = await self.otp_helper.get_resend_cooldown_ttl(email, data.purpose)
            raise ValidationError(
                f"Please wait {retry_after} seconds before resending OTP.",
                code="OTP_RESEND_COOLDOWN",
            )

        user = await User.get_or_none(email=email, deleted_at__isnull=True)
        if not user:
            raise NotFoundError("No account found for this email")

        if data.purpose == OtpPurpose.SIGNUP and user.is_verified:
            raise ConflictError("Email is already verified")

        otp_code, _ = await self.signup_service.create_and_store_otp(user, email)
        await self.otp_helper.set_resend_cooldown(email, data.purpose)

        await publish_event(
            "auth.otp_sent",
            OtpSentEvent(
                user_id=user.id,
                email=user.email,
                purpose=data.purpose.value,
                otp_ref=otp_code,
                tenant_id=user.default_tenant_id,
            ),
        )

        return ResendOtpResponse(
            email=email,
            otp_expires_in_seconds=settings.otp_expire_minutes * 60,
            retry_after_seconds=settings.otp_resend_cooldown_seconds,
        )

    async def _get_active_otp(self, email: str, purpose: OtpPurpose) -> OtpVerification | None:
        cached_id = await self.otp_helper.get_cached_otp_id(email, purpose)
        if cached_id:
            record = await OtpVerification.get_or_none(
                id=UUID(cached_id),
                email=email,
                purpose=purpose,
                is_used=False,
                deleted_at__isnull=True,
            )
            if record:
                return record

        return await OtpVerification.filter(
            email=email,
            purpose=purpose,
            is_used=False,
            deleted_at__isnull=True,
        ).order_by("-created_at").first()

    def _is_expired(self, record: OtpVerification) -> bool:
        expires = record.expires_at
        if expires.tzinfo is None:
            expires = expires.replace(tzinfo=UTC)
        return expires <= datetime.now(UTC)

    async def _is_attempts_exceeded(self, record: OtpVerification) -> bool:
        redis_attempts = await self.otp_helper.get_attempt_count(record.id)
        total_attempts = max(record.attempts, redis_attempts)
        return total_attempts >= record.max_attempts

    async def _record_failed_attempt(self, record: OtpVerification, ttl: int) -> None:
        record.attempts += 1
        await record.save()
        await self.otp_helper.increment_attempt(record.id, ttl)
