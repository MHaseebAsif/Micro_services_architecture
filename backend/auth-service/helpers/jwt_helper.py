import base64
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

from jose import jwt
from jose.exceptions import ExpiredSignatureError, JWTError

from configs.security import load_private_key, load_public_key
from configs.settings import settings
from schemas.token_schemas import TokenPayload
from shared.exceptions.base_exceptions import UnauthorizedError


class JWTErrorCode:
    INVALID = "INVALID_TOKEN"
    EXPIRED = "TOKEN_EXPIRED"
    WRONG_TYPE = "WRONG_TOKEN_TYPE"
    MISSING_CLAIM = "MISSING_CLAIM"


def create_access_token(
    user_id: UUID,
    *,
    email: str | None = None,
    tenant_id: UUID | None = None,
    roles: list[str] | None = None,
    permissions: list[str] | None = None,
) -> tuple[str, str, int]:
    """Issue a signed RS256 access token. Returns (token, jti, expires_in_seconds)."""
    jti = str(uuid4())
    now = datetime.now(UTC)
    expires = now + timedelta(minutes=settings.access_token_expire_minutes)
    expires_in = settings.access_token_expire_minutes * 60

    payload = {
        "sub": str(user_id),
        "email": email,
        "tenant_id": str(tenant_id) if tenant_id else None,
        "roles": roles or [],
        "permissions": permissions or [],
        "jti": jti,
        "iss": settings.jwt_issuer,
        "aud": settings.jwt_audience,
        "type": "access",
        "iat": int(now.timestamp()),
        "exp": int(expires.timestamp()),
    }

    token = jwt.encode(
        payload,
        load_private_key(),
        algorithm=settings.jwt_algorithm,
        headers={"kid": settings.jwt_key_id},
    )
    return token, jti, expires_in


def decode_access_token(token: str, *, verify_exp: bool = True) -> TokenPayload:
    """Validate signature, issuer, audience, expiry, and token type."""
    try:
        options = {"verify_exp": verify_exp, "verify_aud": True}
        payload = jwt.decode(
            token,
            load_public_key(),
            algorithms=[settings.jwt_algorithm],
            audience=settings.jwt_audience,
            issuer=settings.jwt_issuer,
            options=options,
        )
    except ExpiredSignatureError as exc:
        raise UnauthorizedError("Access token has expired", code=JWTErrorCode.EXPIRED) from exc
    except JWTError as exc:
        raise UnauthorizedError("Invalid access token", code=JWTErrorCode.INVALID) from exc

    token_type = payload.get("type")
    if token_type != "access":
        raise UnauthorizedError("Invalid token type", code=JWTErrorCode.WRONG_TYPE)

    try:
        return TokenPayload(
            sub=UUID(payload["sub"]),
            email=payload.get("email"),
            tenant_id=UUID(payload["tenant_id"]) if payload.get("tenant_id") else None,
            roles=payload.get("roles", []),
            permissions=payload.get("permissions", []),
            jti=payload["jti"],
            iss=payload["iss"],
            aud=payload["aud"],
            type=token_type,
            exp=payload["exp"],
            iat=payload["iat"],
        )
    except (KeyError, ValueError) as exc:
        raise UnauthorizedError("Token missing required claims", code=JWTErrorCode.MISSING_CLAIM) from exc


def extract_bearer_token(authorization: str | None) -> str:
    if not authorization:
        raise UnauthorizedError("Authorization header missing")
    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise UnauthorizedError("Invalid authorization header format")
    return parts[1]


def get_jwks() -> dict:
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import rsa

    public_pem = load_public_key()
    public_key = serialization.load_pem_public_key(public_pem.encode())
    if not isinstance(public_key, rsa.RSAPublicKey):
        raise TypeError("Expected RSA public key")

    numbers = public_key.public_numbers()
    n = base64.urlsafe_b64encode(
        numbers.n.to_bytes((numbers.n.bit_length() + 7) // 8, "big")
    ).rstrip(b"=").decode()
    e = base64.urlsafe_b64encode(
        numbers.e.to_bytes((numbers.e.bit_length() + 7) // 8, "big")
    ).rstrip(b"=").decode()

    return {
        "keys": [
            {
                "kty": "RSA",
                "use": "sig",
                "alg": settings.jwt_algorithm,
                "kid": settings.jwt_key_id,
                "n": n,
                "e": e,
            }
        ]
    }
