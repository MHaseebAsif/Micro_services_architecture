from fastapi import Depends, Header
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from helpers.jwt_helper import decode_access_token, extract_bearer_token
from helpers.token_blacklist_helper import TokenBlacklistHelper
from models.user_models import User
from schemas.token_schemas import AuthenticatedUser, TokenPayload
from shared.exceptions.base_exceptions import ForbiddenError, UnauthorizedError

_bearer_scheme = HTTPBearer(auto_error=False)
_blacklist = TokenBlacklistHelper()


async def get_token_payload(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
    authorization: str | None = Header(None),
) -> TokenPayload:
    token = credentials.credentials if credentials else extract_bearer_token(authorization)
    payload = decode_access_token(token)

    if await _blacklist.is_blacklisted(payload.jti):
        raise UnauthorizedError("Token has been revoked", code="TOKEN_REVOKED")

    return payload


async def get_current_user(payload: TokenPayload = Depends(get_token_payload)) -> AuthenticatedUser:
    user = await User.get_or_none(id=payload.sub, deleted_at__isnull=True)
    if not user or not user.is_active:
        raise UnauthorizedError("User account is inactive or not found", code="USER_INACTIVE")

    return AuthenticatedUser(
        user_id=payload.sub,
        email=payload.email or user.email,
        tenant_id=payload.tenant_id or user.default_tenant_id,
        roles=payload.roles,
        permissions=payload.permissions,
        jti=payload.jti,
        token_payload=payload,
    )


async def get_optional_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
) -> AuthenticatedUser | None:
    if credentials is None:
        return None
    try:
        return await get_current_user(await get_token_payload(credentials))
    except UnauthorizedError:
        return None


async def require_verified_user(user: AuthenticatedUser = Depends(get_current_user)) -> AuthenticatedUser:
    db_user = await User.get_or_none(id=user.user_id)
    if not db_user or not db_user.is_verified:
        raise ForbiddenError("Email verification required", code="EMAIL_NOT_VERIFIED")
    return user
