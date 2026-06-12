from datetime import UTC, datetime, timedelta

from configs.settings import settings
from helpers.password_helper import verify_password
from helpers.rate_limit_helper import RateLimitHelper
from models.user_models import User
from schemas.login_schemas import LoginRequest, LoginResponse
from services.rbac_service import RbacService
from services.token_service import TokenService
from shared.constants.redis_keys import login_rate_limit
from shared.exceptions.base_exceptions import UnauthorizedError


class LoginService:
    def __init__(self) -> None:
        self.token_service = TokenService()
        self.rbac_service = RbacService()
        self.rate_limiter = RateLimitHelper()

    async def login(
        self,
        data: LoginRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> LoginResponse:
        email = data.email.lower()

        if not await self.rate_limiter.is_allowed(
            login_rate_limit(email),
            settings.login_rate_limit,
            settings.login_rate_window_seconds,
        ):
            raise UnauthorizedError("Too many login attempts. Try again later.", code="LOGIN_RATE_LIMITED")

        user = await User.get_or_none(email=email, deleted_at__isnull=True)
        if not user or not user.is_active:
            await self._record_failed_login(user)
            raise UnauthorizedError("Invalid email or password", code="INVALID_CREDENTIALS")

        if not verify_password(data.password, user.password_hash):
            await self._record_failed_login(user)
            raise UnauthorizedError("Invalid email or password", code="INVALID_CREDENTIALS")

        if not user.is_verified:
            raise UnauthorizedError(
                "Email not verified. Please verify your OTP first.",
                code="EMAIL_NOT_VERIFIED",
            )

        if user.locked_until:
            locked = user.locked_until
            if locked.tzinfo is None:
                locked = locked.replace(tzinfo=UTC)
            if locked > datetime.now(UTC):
                raise UnauthorizedError("Account is temporarily locked", code="ACCOUNT_LOCKED")

        await self.rate_limiter.reset(login_rate_limit(email))
        user.last_login_at = datetime.now(UTC)
        user.failed_login_attempts = 0
        await user.save()

        tokens = await self.token_service.issue_tokens(
            user,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        roles, _ = await self.rbac_service.get_user_claims(user.id)

        return LoginResponse(
            access_token=tokens.access_token,
            refresh_token=tokens.refresh_token,
            expires_in=tokens.expires_in,
            user_id=user.id,
            email=user.email,
            roles=roles,
        )

    async def _record_failed_login(self, user: User | None) -> None:
        if not user:
            return
        user.failed_login_attempts += 1
        if user.failed_login_attempts >= settings.login_rate_limit:
            user.locked_until = datetime.now(UTC) + timedelta(minutes=15)
        await user.save()
