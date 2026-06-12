from contextvars import ContextVar
from uuid import UUID

from shared.exceptions.base_exceptions import UnauthorizedError

tenant_id_var: ContextVar[UUID | None] = ContextVar("tenant_id", default=None)
user_id_var: ContextVar[UUID | None] = ContextVar("user_id", default=None)


def set_request_context(tenant_id: UUID, user_id: UUID) -> None:
    tenant_id_var.set(tenant_id)
    user_id_var.set(user_id)


def get_tenant_id() -> UUID:
    tenant_id = tenant_id_var.get()
    if tenant_id is None:
        raise UnauthorizedError("Missing tenant context")
    return tenant_id


def get_user_id() -> UUID:
    user_id = user_id_var.get()
    if user_id is None:
        raise UnauthorizedError("Missing user context")
    return user_id


def clear_request_context() -> None:
    tenant_id_var.set(None)
    user_id_var.set(None)


def require_context(x_tenant_id: UUID, x_user_id: UUID) -> None:
    set_request_context(x_tenant_id, x_user_id)
