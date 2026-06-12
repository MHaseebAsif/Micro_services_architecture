from uuid import UUID

from configs.settings import settings
from helpers.ai_client import AIClient
from helpers.event_publisher import publish_event
from helpers.openai_client import OpenAIClient
from models.chat_models import ChatSession, Message, MessageCitation, MessageRole, SessionSettings
from schemas.chat_schemas import (
    ChatSessionResponse,
    CitationResponse,
    CreateChatRequest,
    MessageResponse,
)
from services.session_service import SessionService
from shared.events.chat_events import ChatMessageSentEvent, ChatSessionCreatedEvent
from shared.events.document_events import DocumentDeletedEvent
from shared.exceptions.base_exceptions import ServiceError


RAG_SYSTEM_PROMPT = """You are a helpful AI assistant for a knowledge base platform.
Answer using the provided context when relevant. If context is insufficient, say so clearly.
Be concise, accurate, and cite document references when using retrieved context."""


class ChatService:
    def __init__(self) -> None:
        self.ai_client = AIClient()
        self.openai_client = OpenAIClient()
        self.session_service = SessionService()

    async def create_session(self, data: CreateChatRequest) -> ChatSessionResponse:
        session = await ChatSession.create(
            tenant_id=data.tenant_id,
            user_id=data.user_id,
            title=data.title,
        )
        await SessionSettings.create(
            session=session,
            model_name=data.model_name or settings.default_model_name,
            temperature=data.temperature if data.temperature is not None else settings.default_temperature,
            max_tokens=data.max_tokens or settings.default_max_tokens,
        )

        await publish_event(
            "chat.session_created",
            ChatSessionCreatedEvent(
                tenant_id=data.tenant_id,
                session_id=session.id,
                user_id=data.user_id,
            ),
        )

        return ChatSessionResponse.model_validate(session)

    async def send_message(
        self,
        session_id: UUID,
        tenant_id: UUID,
        user_id: UUID,
        content: str,
    ) -> MessageResponse:
        session = await self.session_service.get_session(session_id, tenant_id)
        session_settings = await SessionSettings.get_or_none(session=session)

        user_message = await Message.create(
            session=session,
            role=MessageRole.USER,
            content=content,
        )

        retrieval = await self.ai_client.retrieve(query=content, tenant_id=tenant_id)
        results = retrieval.get("results", [])

        model_name = session_settings.model_name if session_settings else settings.default_model_name
        temperature = session_settings.temperature if session_settings else settings.default_temperature
        max_tokens = session_settings.max_tokens if session_settings else settings.default_max_tokens

        if self.openai_client.enabled:
            assistant_content = await self._generate_openai_response(
                session=session,
                user_content=content,
                results=results,
                model_name=model_name,
                temperature=temperature,
                max_tokens=max_tokens,
            )
        else:
            assistant_content = self._fallback_response(content, results)

        assistant_message = await Message.create(
            session=session,
            role=MessageRole.ASSISTANT,
            content=assistant_content,
        )

        citations: list[CitationResponse] = []
        for item in results:
            citation = await MessageCitation.create(
                message=assistant_message,
                document_id=UUID(item["document_id"]),
                chunk_id=UUID(item["chunk_id"]),
                score=float(item["score"]),
            )
            citations.append(CitationResponse.model_validate(citation))

        session.title = session.title if session.title != "New Chat" else content[:80]
        await session.save()

        await publish_event(
            "chat.message_sent",
            ChatMessageSentEvent(
                tenant_id=tenant_id,
                session_id=session.id,
                user_id=user_id,
            ),
        )

        return MessageResponse(
            id=assistant_message.id,
            session_id=session.id,
            role=assistant_message.role,
            content=assistant_message.content,
            created_at=assistant_message.created_at,
            citations=citations,
        )

    async def _generate_openai_response(
        self,
        *,
        session: ChatSession,
        user_content: str,
        results: list[dict],
        model_name: str,
        temperature: float,
        max_tokens: int,
    ) -> str:
        context_blocks: list[str] = []
        for i, item in enumerate(results[: settings.retrieval_top_k], start=1):
            text = item.get("text") or item.get("chunk_text")
            if text:
                context_blocks.append(
                    f"[{i}] document={item['document_id']} chunk={item['chunk_id']} "
                    f"(score={float(item['score']):.3f})\n{text}"
                )
            else:
                context_blocks.append(
                    f"[{i}] document={item['document_id']} chunk={item['chunk_id']} "
                    f"(score={float(item['score']):.3f})"
                )

        context_section = "\n\n".join(context_blocks) if context_blocks else "No relevant documents found."

        prior_messages = await Message.filter(session=session).order_by("created_at").limit(20)

        messages: list[dict[str, str]] = [
            {"role": "system", "content": RAG_SYSTEM_PROMPT},
            {
                "role": "system",
                "content": f"Retrieved knowledge base context:\n{context_section}",
            },
        ]

        for msg in prior_messages:
            if msg.role in (MessageRole.USER, MessageRole.ASSISTANT) and msg.content:
                messages.append({"role": msg.role, "content": msg.content})

        if not messages or messages[-1]["content"] != user_content:
            messages.append({"role": "user", "content": user_content})

        try:
            return await self.openai_client.chat(
                messages,
                model=model_name,
                temperature=temperature,
                max_tokens=max_tokens,
            )
        except Exception as exc:
            raise ServiceError(
                message=f"OpenAI chat failed: {exc}",
                code="OPENAI_ERROR",
                status_code=502,
            ) from exc

    def _fallback_response(self, content: str, results: list[dict]) -> str:
        if results:
            context_summary = ", ".join(
                f"doc:{item['document_id']} chunk:{item['chunk_id']} (score={item['score']:.3f})"
                for item in results[:3]
            )
            return (
                f"[OpenAI not configured — set OPENAI_API_KEY] "
                f"Based on retrieved context [{context_summary}]: {content}"
            )
        return (
            f"[OpenAI not configured — set OPENAI_API_KEY] "
            f"No relevant documents found for: {content}"
        )

    async def handle_document_deleted(self, payload: dict) -> None:
        event = DocumentDeletedEvent.model_validate(payload)
        await MessageCitation.filter(document_id=event.document_id).delete()
