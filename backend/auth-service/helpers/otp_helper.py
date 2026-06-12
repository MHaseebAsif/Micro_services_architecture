import hashlib
import hmac
import json
import secrets
from datetime import UTC, datetime
from uuid import UUID

from configs.settings import settings
from helpers.redis_helper import redis_delete, redis_exists, redis_get, redis_setex, redis_ttl
from models.otp_models import OtpPurpose, OtpVerification
from shared.constants.redis_keys import otp_attempts, otp_resend_cooldown, otp_resend_rate_limit, otp_signup, otp_storage


class OtpHelper:
    @staticmethod
    def generate_code() -> str:
        upper = 10**settings.otp_length
        return str(secrets.randbelow(upper)).zfill(settings.otp_length)

    @staticmethod
    def hash_code(code: str) -> str:
        return hashlib.sha256(code.encode()).hexdigest()

    @staticmethod
    def verify_code(plain_code: str, code_hash: str) -> bool:
        return hmac.compare_digest(OtpHelper.hash_code(plain_code), code_hash)

    @staticmethod
    def expires_in_seconds(expires_at: datetime) -> int:
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=UTC)
        remaining = int((expires_at - datetime.now(UTC)).total_seconds())
        return max(remaining, 0)

    async def store_otp_redis(
        self,
        email: str,
        purpose: OtpPurpose,
        otp_id: UUID,
        ttl: int,
    ) -> None:
        """Store OTP metadata in Redis (never plaintext code)."""
        payload = json.dumps({"otp_id": str(otp_id), "purpose": purpose.value})
        await redis_setex(otp_storage(email, purpose.value), ttl, payload)
        if purpose == OtpPurpose.SIGNUP:
            await redis_setex(otp_signup(email), ttl, str(otp_id))

    async def get_otp_from_redis(self, email: str, purpose: OtpPurpose) -> str | None:
        raw = await redis_get(otp_storage(email, purpose.value))
        if raw:
            data = json.loads(raw)
            return data.get("otp_id")
        if purpose == OtpPurpose.SIGNUP:
            return await redis_get(otp_signup(email))
        return None

    async def cache_active_otp(self, email: str, purpose: OtpPurpose, otp_id: UUID, ttl: int) -> None:
        await self.store_otp_redis(email, purpose, otp_id, ttl)

    async def get_cached_otp_id(self, email: str, purpose: OtpPurpose) -> str | None:
        return await self.get_otp_from_redis(email, purpose)

    async def clear_otp_cache(self, email: str, purpose: OtpPurpose, otp_id: UUID) -> None:
        keys = [
            otp_attempts(str(otp_id)),
            otp_storage(email, purpose.value),
        ]
        if purpose == OtpPurpose.SIGNUP:
            keys.append(otp_signup(email))
        await redis_delete(*keys)

    async def increment_attempt(self, otp_id: UUID, ttl: int) -> int:
        key = otp_attempts(str(otp_id))
        from helpers.redis_helper import redis_incr_with_expiry

        return await redis_incr_with_expiry(key, ttl)

    async def get_attempt_count(self, otp_id: UUID) -> int:
        value = await redis_get(otp_attempts(str(otp_id)))
        return int(value) if value else 0

    async def check_resend_cooldown(self, email: str, purpose: OtpPurpose) -> bool:
        return await redis_exists(otp_resend_cooldown(email, purpose.value))

    async def get_resend_cooldown_ttl(self, email: str, purpose: OtpPurpose) -> int:
        return await redis_ttl(otp_resend_cooldown(email, purpose.value))

    async def set_resend_cooldown(self, email: str, purpose: OtpPurpose) -> None:
        await redis_setex(
            otp_resend_cooldown(email, purpose.value),
            settings.otp_resend_cooldown_seconds,
            "1",
        )

    async def invalidate_active_otps(self, email: str, purpose: OtpPurpose) -> None:
        now = datetime.now(UTC)
        records = await OtpVerification.filter(
            email=email,
            purpose=purpose,
            is_used=False,
            deleted_at__isnull=True,
        )
        for record in records:
            record.is_used = True
            record.used_at = now
            await record.save()
            await self.clear_otp_cache(email, purpose, record.id)
