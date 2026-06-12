from uuid import UUID

from fastapi import APIRouter, Depends

from helpers.request_context import RequestContext, get_request_context
from schemas.user_schemas import UserProfileResponse, UserProfileUpdateRequest
from services.user_service import UserService
from shared.exceptions.base_exceptions import ServiceError

router = APIRouter(prefix="/api/v1/users", tags=["users"])
user_service = UserService()


@router.get("/me", response_model=UserProfileResponse)
async def get_me(ctx: RequestContext = Depends(get_request_context)) -> UserProfileResponse:
    try:
        if not ctx.user_id:
            raise _unauthorized()
        profile = await user_service.get_profile(ctx.user_id)
        return UserProfileResponse.model_validate(profile)
    except ServiceError as exc:
        raise _http_error(exc)


@router.patch("/me", response_model=UserProfileResponse)
async def update_me(
    data: UserProfileUpdateRequest,
    ctx: RequestContext = Depends(get_request_context),
) -> UserProfileResponse:
    try:
        if not ctx.user_id:
            raise _unauthorized()
        profile = await user_service.update_profile(ctx.user_id, data)
        return UserProfileResponse.model_validate(profile)
    except ServiceError as exc:
        raise _http_error(exc)


@router.get("/{user_id}", response_model=UserProfileResponse)
async def get_user(
    user_id: UUID,
    ctx: RequestContext = Depends(get_request_context),
) -> UserProfileResponse:
    try:
        if not ctx.user_id:
            raise _unauthorized()
        profile = await user_service.get_profile_for_viewer(ctx.user_id, user_id)
        return UserProfileResponse.model_validate(profile)
    except ServiceError as exc:
        raise _http_error(exc)


def _unauthorized():
    from shared.exceptions.base_exceptions import UnauthorizedError

    return _http_error(UnauthorizedError("Missing user context"))


def _http_error(exc: ServiceError):
    from fastapi import HTTPException

    return HTTPException(status_code=exc.status_code, detail={"code": exc.code, "message": exc.message})
