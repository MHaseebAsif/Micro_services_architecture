from fastapi import APIRouter, Depends

from helpers.auth_dependencies import get_current_user
from helpers.rbac_helper import require_permissions, require_roles
from schemas.rbac_schemas import PermissionsResponse, RolesResponse
from schemas.token_schemas import AuthenticatedUser
from services.rbac_service import RbacService

router = APIRouter(prefix="/api/v1/auth", tags=["rbac"])
rbac_service = RbacService()


@router.get("/me/permissions", response_model=PermissionsResponse)
async def my_permissions(user: AuthenticatedUser = Depends(get_current_user)) -> PermissionsResponse:
    permissions = await rbac_service.get_user_permissions(user.user_id)
    return PermissionsResponse(user_id=user.user_id, permissions=permissions)


@router.get("/me/roles", response_model=RolesResponse)
async def my_roles(user: AuthenticatedUser = Depends(get_current_user)) -> RolesResponse:
    roles = await rbac_service.get_user_roles(user.user_id)
    return RolesResponse(user_id=user.user_id, roles=roles)


@router.get("/admin/ping")
async def admin_ping(
    user: AuthenticatedUser = Depends(require_roles("admin", "super_admin")),
) -> dict:
    return {"message": "admin access granted", "user_id": str(user.user_id)}


@router.get("/documents/ping")
async def documents_ping(
    user: AuthenticatedUser = Depends(require_permissions("documents:read")),
) -> dict:
    return {"message": "documents:read granted", "user_id": str(user.user_id)}
