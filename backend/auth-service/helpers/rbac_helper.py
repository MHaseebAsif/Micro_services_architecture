from collections.abc import Callable

from fastapi import Depends

from helpers.auth_dependencies import get_current_user
from schemas.token_schemas import AuthenticatedUser
from shared.exceptions.base_exceptions import ForbiddenError


def require_roles(*required_roles: str) -> Callable:
    """FastAPI dependency factory — user must have at least one of the required roles."""

    async def _checker(user: AuthenticatedUser = Depends(get_current_user)) -> AuthenticatedUser:
        if not user.has_any_role(*required_roles):
            raise ForbiddenError(
                f"Requires one of roles: {', '.join(required_roles)}",
                code="INSUFFICIENT_ROLE",
            )
        return user

    return _checker


def require_permissions(*required_permissions: str) -> Callable:
    """FastAPI dependency factory — user must have at least one of the required permissions."""

    async def _checker(user: AuthenticatedUser = Depends(get_current_user)) -> AuthenticatedUser:
        if not user.has_any_permission(*required_permissions):
            raise ForbiddenError(
                f"Requires one of permissions: {', '.join(required_permissions)}",
                code="INSUFFICIENT_PERMISSION",
            )
        return user

    return _checker


def require_all_permissions(*required_permissions: str) -> Callable:
    """User must have every listed permission."""

    async def _checker(user: AuthenticatedUser = Depends(get_current_user)) -> AuthenticatedUser:
        missing = [p for p in required_permissions if not user.has_permission(p)]
        if missing:
            raise ForbiddenError(
                f"Missing permissions: {', '.join(missing)}",
                code="INSUFFICIENT_PERMISSION",
            )
        return user

    return _checker
