from uuid import UUID

from fastapi import APIRouter, Query

from helpers.request_context import clear_request_context, set_request_context
from schemas.chat_schemas import (
    ChatHistoryResponse,
    ChatSessionResponse,
    CreateChatRequest,
    MessageResponse,
    SendMessageRequest,
)
from services.chat_service import ChatService
from services.session_service import SessionService
from shared.exceptions.base_exceptions import ServiceError

router = APIRouter(prefix="/api/v1/chats", tags=["chats"])
chat_service = ChatService()
session_service = SessionService()


@router.post("", response_model=ChatSessionResponse)
async def create_chat(data: CreateChatRequest) -> ChatSessionResponse:
    try:
        set_request_context(data.tenant_id, data.user_id)
        return await chat_service.create_session(data)
    except ServiceError as exc:
        raise _http_error(exc)
    finally:
        clear_request_context()


@router.get("", response_model=list[ChatSessionResponse])
async def list_chats(
    tenant_id: UUID = Query(...),
    user_id: UUID = Query(...),
) -> list[ChatSessionResponse]:
    try:
        set_request_context(tenant_id, user_id)
        return await session_service.list_sessions(tenant_id, user_id)
    except ServiceError as exc:
        raise _http_error(exc)
    finally:
        clear_request_context()


@router.get("/{session_id}", response_model=ChatHistoryResponse)
async def get_chat_history(
    session_id: UUID,
    tenant_id: UUID = Query(...),
) -> ChatHistoryResponse:
    try:
        set_request_context(tenant_id)
        return await session_service.get_history(session_id, tenant_id)
    except ServiceError as exc:
        raise _http_error(exc)
    finally:
        clear_request_context()


@router.post("/{session_id}/messages", response_model=MessageResponse)
async def send_message(
    session_id: UUID,
    data: SendMessageRequest,
    tenant_id: UUID = Query(...),
) -> MessageResponse:
    try:
        set_request_context(tenant_id, data.user_id)
        return await chat_service.send_message(
            session_id=session_id,
            tenant_id=tenant_id,
            user_id=data.user_id,
            content=data.content,
        )
    except ServiceError as exc:
        raise _http_error(exc)
    finally:
        clear_request_context()


def _http_error(exc: ServiceError):
    from fastapi import HTTPException

    return HTTPException(status_code=exc.status_code, detail={"code": exc.code, "message": exc.message})
