from fastapi import APIRouter, Depends, Header

from helpers.auth_dependencies import get_current_user
from helpers.jwt_helper import get_jwks
from schemas.token_schemas import AuthenticatedUser, RefreshRequest, TokenResponse
from services.auth_service import AuthService
from services.token_service import TokenService
from shared.exceptions.base_exceptions import ServiceError

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])
auth_service = AuthService()
token_service = TokenService()


@router.post("/refresh", response_model=TokenResponse)
async def refresh(data: RefreshRequest) -> TokenResponse:
    try:
        return await token_service.refresh(data.refresh_token)
    except ServiceError as exc:
        raise _http_error(exc)


@router.post("/logout", status_code=204)
async def logout(
    user: AuthenticatedUser = Depends(get_current_user),
    authorization: str = Header(...),
    refresh_token: str | None = None,
) -> None:
    access_token = authorization.replace("Bearer ", "")
    await auth_service.logout(access_token, refresh_token)


@router.get("/.well-known/jwks.json")
async def jwks() -> dict:
    return get_jwks()


def _http_error(exc: ServiceError):
    from fastapi import HTTPException

    return HTTPException(status_code=exc.status_code, detail={"code": exc.code, "message": exc.message})
