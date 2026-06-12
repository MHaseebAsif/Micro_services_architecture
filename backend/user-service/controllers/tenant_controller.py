from uuid import UUID

from fastapi import APIRouter, Depends, Response

from helpers.request_context import RequestContext, get_request_context
from schemas.user_schemas import (
    AddMemberRequest,
    ChangeRoleRequest,
    RBACResponse,
    TenantCreateRequest,
    TenantMemberResponse,
    TenantResponse,
    TenantUpdateRequest,
)
from services.tenant_service import TenantService
from services.user_service import UserService
from shared.exceptions.base_exceptions import ServiceError, UnauthorizedError

router = APIRouter(prefix="/api/v1/tenants", tags=["tenants"])
user_service = UserService()
tenant_service = TenantService()


@router.get("", response_model=list[TenantResponse])
async def list_tenants(ctx: RequestContext = Depends(get_request_context)) -> list[TenantResponse]:
    try:
        _require_user(ctx)
        tenants = await user_service.list_tenants(ctx.user_id)
        return [TenantResponse.model_validate(tenant) for tenant in tenants]
    except ServiceError as exc:
        raise _http_error(exc)


@router.post("", response_model=TenantResponse, status_code=201)
async def create_tenant(
    data: TenantCreateRequest,
    ctx: RequestContext = Depends(get_request_context),
) -> TenantResponse:
    try:
        _require_user(ctx)
        tenant = await user_service.create_tenant(ctx.user_id, data)
        return TenantResponse.model_validate(tenant)
    except ServiceError as exc:
        raise _http_error(exc)


@router.get("/{tenant_id}", response_model=TenantResponse)
async def get_tenant(
    tenant_id: UUID,
    ctx: RequestContext = Depends(get_request_context),
) -> TenantResponse:
    try:
        _require_user(ctx)
        tenant = await tenant_service.get_tenant(tenant_id, ctx.user_id)
        return TenantResponse.model_validate(tenant)
    except ServiceError as exc:
        raise _http_error(exc)


@router.patch("/{tenant_id}", response_model=TenantResponse)
async def update_tenant(
    tenant_id: UUID,
    data: TenantUpdateRequest,
    ctx: RequestContext = Depends(get_request_context),
) -> TenantResponse:
    try:
        _require_user(ctx)
        tenant = await tenant_service.update_tenant(tenant_id, ctx.user_id, data)
        return TenantResponse.model_validate(tenant)
    except ServiceError as exc:
        raise _http_error(exc)


@router.delete("/{tenant_id}", status_code=204)
async def delete_tenant(
    tenant_id: UUID,
    ctx: RequestContext = Depends(get_request_context),
) -> Response:
    try:
        _require_user(ctx)
        await tenant_service.delete_tenant(tenant_id, ctx.user_id)
        return Response(status_code=204)
    except ServiceError as exc:
        raise _http_error(exc)


@router.get("/{tenant_id}/members", response_model=list[TenantMemberResponse])
async def list_members(
    tenant_id: UUID,
    ctx: RequestContext = Depends(get_request_context),
) -> list[TenantMemberResponse]:
    try:
        _require_user(ctx)
        members = await tenant_service.list_members(tenant_id, ctx.user_id)
        return [_member_response(member) for member in members]
    except ServiceError as exc:
        raise _http_error(exc)


@router.post("/{tenant_id}/members", response_model=TenantMemberResponse, status_code=201)
async def add_member(
    tenant_id: UUID,
    data: AddMemberRequest,
    ctx: RequestContext = Depends(get_request_context),
) -> TenantMemberResponse:
    try:
        _require_user(ctx)
        member = await tenant_service.add_member(tenant_id, ctx.user_id, data.user_id, data.role)
        return _member_response(member)
    except ServiceError as exc:
        raise _http_error(exc)


@router.patch("/{tenant_id}/members/{member_user_id}", response_model=TenantMemberResponse)
async def change_member_role(
    tenant_id: UUID,
    member_user_id: UUID,
    data: ChangeRoleRequest,
    ctx: RequestContext = Depends(get_request_context),
) -> TenantMemberResponse:
    try:
        _require_user(ctx)
        member = await tenant_service.change_role(tenant_id, ctx.user_id, member_user_id, data.role)
        return _member_response(member)
    except ServiceError as exc:
        raise _http_error(exc)


@router.get("/{tenant_id}/rbac", response_model=RBACResponse)
async def get_rbac(
    tenant_id: UUID,
    ctx: RequestContext = Depends(get_request_context),
) -> RBACResponse:
    try:
        _require_user(ctx)
        rbac = await tenant_service.get_rbac(tenant_id, ctx.user_id)
        return RBACResponse(
            tenant_id=UUID(rbac["tenant_id"]),
            user_id=UUID(rbac["user_id"]),
            role=rbac["role"],
            permissions=rbac["permissions"],
        )
    except ServiceError as exc:
        raise _http_error(exc)


def _member_response(member) -> TenantMemberResponse:
    return TenantMemberResponse(
        id=member.id,
        tenant_id=member.tenant_id,
        user_id=member.user_id,
        role=member.role,
    )


def _require_user(ctx: RequestContext) -> None:
    if not ctx.user_id:
        raise UnauthorizedError("Missing user context")


def _http_error(exc: ServiceError):
    from fastapi import HTTPException

    return HTTPException(status_code=exc.status_code, detail={"code": exc.code, "message": exc.message})
