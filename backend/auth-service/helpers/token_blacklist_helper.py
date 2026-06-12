from datetime import UTC, datetime

from helpers.redis_helper import redis_exists, redis_setex
from schemas.token_schemas import TokenPayload
from shared.constants.redis_keys import jwt_blacklist


class TokenBlacklistHelper:
    """Redis-backed JWT revocation list keyed by jti with TTL = remaining token life."""

    @staticmethod
    def _ttl_from_payload(payload: TokenPayload) -> int:
        remaining = payload.exp - int(datetime.now(UTC).timestamp())
        return max(remaining, 1)

    async def blacklist(self, payload: TokenPayload) -> None:
        await redis_setex(jwt_blacklist(payload.jti), self._ttl_from_payload(payload), "1")

    async def is_blacklisted(self, jti: str) -> bool:
        return await redis_exists(jwt_blacklist(jti))
