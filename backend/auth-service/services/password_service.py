from datetime import UTC, datetime, timedelta

from configs.settings import settings
from helpers.event_publisher import publish_event, publish_events
from helpers.password_helper import hash_password
from helpers.rate_limit_helper import RateLimitHelper
from helpers.reset_token_helper import ResetTokenHelper
from helpers.session_cache_helper import SessionCacheHelper
from models.token_models import PasswordResetToken
from models.user_models import User
from schemas.password_schemas import (
    ForgotPasswordRequest,
    ForgotPasswordResponse,
    ResetPasswordRequest,
    ResetPasswordResponse,
)
from services.token_service import TokenService
from shared.constants.redis_keys import forgot_password_rate_limit, password_reset_token
from shared.events.auth_events import (
    ForgotPasswordEvent,
    PasswordChangedEvent,
    PasswordResetRequestedEvent,
)
from shared.exceptions.base_exceptions import ValidationError


class PasswordService:
    def __init__(self) -> None:
        self.token_service = TokenService()
        self.reset_helper = ResetTokenHelper()
        self.rate_limiter = RateLimitHelper()
        self.session_cache = SessionCacheHelper()

    async def forgot_password(self, data: ForgotPasswordRequest) -> ForgotPasswordResponse:
        email = data.email.lower()

        if not await self.rate_limiter.is_allowed(
            forgot_password_rate_limit(email),
            settings.forgot_password_rate_limit,
            settings.forgot_password_rate_window_seconds,
        ):
            return ForgotPasswordResponse(
                message="If the email exists, a password reset link has been sent.",
                retry_after_seconds=settings.forgot_password_rate_window_seconds,
            )

        user = await User.get_or_none(email=email, deleted_at__isnull=True)
        if not user:
            return ForgotPasswordResponse()

        await self._invalidate_existing_reset_tokens(user)

        plain_token = self.reset_helper.generate_token()
        token_hash = self.reset_helper.hash_token(plain_token)
        expires_at = datetime.now(UTC) + timedelta(minutes=settings.password_reset_expire_minutes)
        ttl = settings.password_reset_expire_minutes * 60

        await PasswordResetToken.create(
            user=user,
            token_hash=token_hash,
            expires_at=expires_at,
        )

        from helpers.redis_helper import redis_setex

        await redis_setex(password_reset_token(token_hash), ttl, str(user.id))

        forgot_event = ForgotPasswordEvent(
            user_id=user.id,
            email=user.email,
            reset_token_ref=plain_token,
            expires_at=expires_at,
            tenant_id=user.default_tenant_id,
        )
        legacy_event = PasswordResetRequestedEvent(
            user_id=user.id,
            email=user.email,
            reset_token_ref=plain_token,
            expires_at=expires_at,
            tenant_id=user.default_tenant_id,
        )
        await publish_events([
            ("forgot.password", forgot_event),
            ("auth.password_reset_requested", legacy_event),
        ])

        return ForgotPasswordResponse()

    async def reset_password(self, data: ResetPasswordRequest) -> ResetPasswordResponse:
        token_hash = self.reset_helper.hash_token(data.token)

        from helpers.redis_helper import redis_get

        cached_user_id = await redis_get(password_reset_token(token_hash))
        record = await PasswordResetToken.get_or_none(
            token_hash=token_hash,
            is_used=False,
            deleted_at__isnull=True,
        )

        if not record:
            raise ValidationError("Invalid or expired reset token", code="INVALID_RESET_TOKEN")

        expires = record.expires_at
        if expires.tzinfo is None:
            expires = expires.replace(tzinfo=UTC)
        if expires <= datetime.now(UTC):
            raise ValidationError("Reset token has expired", code="RESET_TOKEN_EXPIRED")

        if cached_user_id is None:
            raise ValidationError("Reset token has been revoked", code="RESET_TOKEN_REVOKED")

        user = await record.user
        user.password_hash = hash_password(data.new_password)
        await user.save()

        now = datetime.now(UTC)
        record.is_used = True
        record.used_at = now
        await record.save()

        from helpers.redis_helper import redis_delete

        await redis_delete(password_reset_token(token_hash))
        await self.token_service.revoke_all_user_tokens(user.id)
        await self.session_cache.invalidate_all_user_sessions(user.id)

        changed_event = PasswordChangedEvent(
            user_id=user.id,
            email=user.email,
            tenant_id=user.default_tenant_id,
        )
        await publish_event("password.changed", changed_event)

        return ResetPasswordResponse()

    async def _invalidate_existing_reset_tokens(self, user: User) -> None:
        from helpers.redis_helper import redis_delete

        now = datetime.now(UTC)
        tokens = await PasswordResetToken.filter(
            user_id=user.id,
            is_used=False,
            deleted_at__isnull=True,
        )
        keys = []
        for token in tokens:
            token.is_used = True
            token.used_at = now
            await token.save()
            keys.append(password_reset_token(token.token_hash))
        if keys:
            await redis_delete(*keys)
