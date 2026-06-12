from contextvars import ContextVar
from uuid import UUID

tenant_id_var: ContextVar[UUID | None] = ContextVar("tenant_id", default=None)
user_id_var: ContextVar[UUID | None] = ContextVar("user_id", default=None)


def set_request_context(tenant_id: UUID | None, user_id: UUID | None = None) -> None:
    tenant_id_var.set(tenant_id)
    user_id_var.set(user_id)


def get_tenant_id() -> UUID | None:
    return tenant_id_var.get()


def get_user_id() -> UUID | None:
    return user_id_var.get()


def clear_request_context() -> None:
    tenant_id_var.set(None)
    user_id_var.set(None)
