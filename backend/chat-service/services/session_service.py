from uuid import UUID

from models.chat_models import ChatSession, Message, MessageCitation
from schemas.chat_schemas import ChatHistoryResponse, ChatSessionResponse, CitationResponse, MessageResponse
from shared.exceptions.base_exceptions import NotFoundError


class SessionService:
    async def list_sessions(self, tenant_id: UUID, user_id: UUID) -> list[ChatSessionResponse]:
        sessions = await ChatSession.filter(tenant_id=tenant_id, user_id=user_id).order_by("-updated_at")
        return [ChatSessionResponse.model_validate(session) for session in sessions]

    async def get_session(self, session_id: UUID, tenant_id: UUID) -> ChatSession:
        session = await ChatSession.get_or_none(id=session_id, tenant_id=tenant_id)
        if session is None:
            raise NotFoundError("Chat session not found")
        return session

    async def get_history(self, session_id: UUID, tenant_id: UUID) -> ChatHistoryResponse:
        session = await self.get_session(session_id, tenant_id)
        messages = await Message.filter(session_id=session.id).order_by("created_at").prefetch_related("citations")

        message_responses: list[MessageResponse] = []
        for message in messages:
            citations = [
                CitationResponse.model_validate(citation)
                for citation in await MessageCitation.filter(message_id=message.id)
            ]
            message_responses.append(
                MessageResponse(
                    id=message.id,
                    session_id=session.id,
                    role=message.role,
                    content=message.content,
                    created_at=message.created_at,
                    citations=citations,
                )
            )

        return ChatHistoryResponse(
            session=ChatSessionResponse.model_validate(session),
            messages=message_responses,
        )
