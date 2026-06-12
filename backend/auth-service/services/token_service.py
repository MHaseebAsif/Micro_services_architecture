import hashlib
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

from configs.settings import settings
from helpers.jwt_helper import create_access_token, decode_access_token
from helpers.password_helper import generate_token
from helpers.redis_helper import redis_delete, redis_setex
from helpers.session_cache_helper import SessionCacheHelper
from helpers.token_blacklist_helper import TokenBlacklistHelper
from models.token_models import RefreshToken
from models.user_models import User
from schemas.token_schemas import TokenResponse
from services.rbac_service import RbacService
from shared.constants.redis_keys import refresh_session, refresh_token_family
from shared.exceptions.base_exceptions import UnauthorizedError


class TokenService:
    def __init__(self) -> None:
        self.rbac_service = RbacService()
        self.blacklist = TokenBlacklistHelper()
        self.session_cache = SessionCacheHelper()

    @staticmethod
    def _hash_token(token: str) -> str:
        return hashlib.sha256(token.encode()).hexdigest()

    async def issue_tokens(
        self,
        user: User,
        *,
        session_id: UUID | None = None,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> TokenResponse:
        roles, permissions = await self.rbac_service.get_user_claims(user.id)
        access_token, _, expires_in = create_access_token(
            user.id,
            email=user.email,
            tenant_id=user.default_tenant_id,
            roles=roles,
            permissions=permissions,
        )

        refresh_token = generate_token()
        session_id = session_id or uuid4()
        token_hash = self._hash_token(refresh_token)
        expires_at = datetime.now(UTC) + timedelta(days=settings.refresh_token_expire_days)

        await RefreshToken.create(
            user=user,
            token_hash=token_hash,
            session_id=session_id,
            expires_at=expires_at,
            ip_address=ip_address,
            user_agent=user_agent,
        )

        ttl = settings.refresh_token_expire_days * 86400
        await redis_setex(refresh_session(str(user.id), str(session_id)), ttl, token_hash)
        await redis_setex(refresh_token_family(str(session_id)), ttl, str(user.id))
        await self.session_cache.cache_session(
            user.id,
            session_id,
            {"token_hash": token_hash, "ip": ip_address, "user_agent": user_agent},
            ttl,
        )

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=expires_in,
        )

    async def refresh(self, refresh_token: str) -> TokenResponse:
        token_hash = self._hash_token(refresh_token)
        record = await RefreshToken.get_or_none(token_hash=token_hash, deleted_at__isnull=True)

        if not record:
            raise UnauthorizedError("Invalid refresh token", code="INVALID_REFRESH_TOKEN")

        if record.is_revoked:
            await self._revoke_session_family(record.session_id, record.user_id)
            raise UnauthorizedError(
                "Refresh token reuse detected — session revoked",
                code="TOKEN_REUSE_DETECTED",
            )

        now = datetime.now(UTC)
        expires_at = record.expires_at
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=UTC)

        if expires_at < now:
            raise UnauthorizedError("Refresh token has expired", code="REFRESH_TOKEN_EXPIRED")

        user = await record.user
        if not user.is_active or user.deleted_at is not None:
            raise UnauthorizedError("User account is inactive", code="USER_INACTIVE")

        record.is_revoked = True
        record.revoked_at = now
        await record.save()

        response = await self.issue_tokens(
            user,
            session_id=record.session_id,
            ip_address=record.ip_address,
            user_agent=record.user_agent,
        )

        new_hash = self._hash_token(response.refresh_token)
        new_record = await RefreshToken.get_or_none(token_hash=new_hash)
        if new_record:
            record.replaced_by_id = new_record.id
            await record.save()

        return response

    async def revoke_access_token(self, token: str) -> None:
        payload = decode_access_token(token)
        await self.blacklist.blacklist(payload)

    async def revoke_refresh_token(self, refresh_token: str) -> None:
        token_hash = self._hash_token(refresh_token)
        record = await RefreshToken.get_or_none(token_hash=token_hash, deleted_at__isnull=True)
        if not record:
            return

        now = datetime.now(UTC)
        record.is_revoked = True
        record.revoked_at = now
        await record.save()
        await redis_delete(
            refresh_session(str(record.user_id), str(record.session_id)),
        )

    async def revoke_all_user_tokens(self, user_id: UUID) -> None:
        now = datetime.now(UTC)
        tokens = await RefreshToken.filter(user_id=user_id, is_revoked=False, deleted_at__isnull=True)
        for token in tokens:
            token.is_revoked = True
            token.revoked_at = now
            await token.save()
            await redis_delete(refresh_session(str(user_id), str(token.session_id)))

    async def _revoke_session_family(self, session_id: UUID, user_id: UUID) -> None:
        now = datetime.now(UTC)
        tokens = await RefreshToken.filter(
            session_id=session_id,
            user_id=user_id,
            deleted_at__isnull=True,
        )
        for token in tokens:
            token.is_revoked = True
            token.revoked_at = now
            await token.save()
        await redis_delete(
            refresh_session(str(user_id), str(session_id)),
            refresh_token_family(str(session_id)),
        )
