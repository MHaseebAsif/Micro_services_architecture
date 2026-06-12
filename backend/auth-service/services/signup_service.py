from datetime import UTC, datetime, timedelta
from uuid import uuid4

from configs.settings import settings
from helpers.event_publisher import publish_events
from helpers.otp_helper import OtpHelper
from helpers.password_helper import hash_password
from models.otp_models import OtpPurpose, OtpVerification
from models.rbac_models import Role, UserRole
from models.user_models import User
from schemas.signup_schemas import SignupRequest, SignupResponse
from shared.events.auth_events import (
    EmailVerificationSentEvent,
    OtpSentEvent,
    UserCreatedEvent,
    UserRegisteredEvent,
)
from shared.exceptions.base_exceptions import ConflictError


class SignupService:
    def __init__(self) -> None:
        self.otp_helper = OtpHelper()

    async def signup(self, data: SignupRequest) -> SignupResponse:
        email = data.email.lower()

        if await User.filter(email=email, deleted_at__isnull=True).exists():
            raise ConflictError("An account with this email already exists")

        tenant_id = uuid4()
        user = await User.create(
            id=uuid4(),
            email=email,
            full_name=data.name,
            password_hash=hash_password(data.password),
            default_tenant_id=tenant_id,
            is_verified=False,
        )

        await self._assign_default_role(user)
        otp_code, _otp_record = await self.create_and_store_otp(user, email)

        created = UserCreatedEvent(
            user_id=user.id,
            email=user.email,
            full_name=user.full_name,
            tenant_id=tenant_id,
        )
        registered = UserRegisteredEvent(
            user_id=user.id,
            email=user.email,
            full_name=user.full_name,
            tenant_id=tenant_id,
        )
        await publish_events([
            ("user.created", created),
            ("user.registered", registered),
            (
                "auth.otp_sent",
                OtpSentEvent(
                    user_id=user.id,
                    email=user.email,
                    purpose=OtpPurpose.SIGNUP.value,
                    otp_ref=otp_code,
                    tenant_id=tenant_id,
                ),
            ),
            (
                "auth.email_verification_sent",
                EmailVerificationSentEvent(
                    user_id=user.id,
                    email=user.email,
                    verification_ref=otp_code,
                    tenant_id=tenant_id,
                ),
            ),
        ])

        return SignupResponse(
            user_id=user.id,
            email=user.email,
            otp_expires_in_seconds=settings.otp_expire_minutes * 60,
        )

    async def _assign_default_role(self, user: User) -> None:
        member_role = await Role.get_or_none(slug="member", deleted_at__isnull=True)
        if member_role:
            await UserRole.create(user=user, role=member_role)

    async def create_and_store_otp(self, user: User, email: str) -> tuple[str, OtpVerification]:
        await self.otp_helper.invalidate_active_otps(email, OtpPurpose.SIGNUP)

        otp_code = self.otp_helper.generate_code()
        expires_at = datetime.now(UTC) + timedelta(minutes=settings.otp_expire_minutes)
        ttl = settings.otp_expire_minutes * 60

        record = await OtpVerification.create(
            user=user,
            email=email,
            purpose=OtpPurpose.SIGNUP,
            code_hash=self.otp_helper.hash_code(otp_code),
            expires_at=expires_at,
            max_attempts=settings.otp_max_attempts,
        )

        await self.otp_helper.cache_active_otp(email, OtpPurpose.SIGNUP, record.id, ttl)
        return otp_code, record
