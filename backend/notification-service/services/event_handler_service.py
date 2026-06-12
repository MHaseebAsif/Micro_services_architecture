import logging
from uuid import UUID

from configs.settings import settings
from models.notification_models import ProcessedEvent
from services.email_service import EmailService
from shared.events.auth_events import (
    EmailVerificationSentEvent,
    ForgotPasswordEvent,
    LegacyUserVerifiedEvent,
    OtpSentEvent,
    PasswordResetRequestedEvent,
    UserCreatedEvent,
    UserVerifiedEvent,
)
from shared.events.document_events import DocumentIndexCompletedEvent, DocumentIndexFailedEvent
from shared.events.user_events import UserRoleChangedEvent
from helpers.dedup_helper import is_event_processed, mark_event_processed, try_acquire_event

logger = logging.getLogger(__name__)


class EventHandlerService:
    def __init__(self) -> None:
        self.email_service = EmailService()

    async def handle_event(self, event_type: str, payload: dict) -> None:
        event_id = UUID(payload["event_id"])

        if await is_event_processed(event_id):
            return

        if await ProcessedEvent.filter(event_id=event_id).exists():
            await mark_event_processed(event_id)
            return

        if not await try_acquire_event(event_id):
            return

        try:
            await self._dispatch(event_type, payload)
            await ProcessedEvent.create(event_id=event_id, event_type=event_type)
            await mark_event_processed(event_id)
        except Exception:
            logger.exception("Failed to handle event %s (%s)", event_id, event_type)
            raise

    async def _dispatch(self, event_type: str, payload: dict) -> None:
        handlers = {
            "auth.otp_sent": self._handle_otp_sent,
            "auth.email_verification_sent": self._handle_email_verification,
            "user.created": self._handle_user_created,
            "user.verified": self._handle_user_verified,
            "auth.user_verified": self._handle_user_verified_legacy,
            "forgot.password": self._handle_forgot_password,
            "auth.password_reset_requested": self._handle_password_reset,
            "document.index_completed": self._handle_document_index_completed,
            "document.index_failed": self._handle_document_index_failed,
            "user.role_changed": self._handle_role_changed,
        }
        handler = handlers.get(event_type)
        if handler is None:
            logger.warning("No handler for event type %s", event_type)
            return
        await handler(payload)

    async def _handle_otp_sent(self, payload: dict) -> None:
        event = OtpSentEvent.model_validate(payload)
        await self.email_service.send_otp_email(
            user_id=event.user_id,
            email=str(event.email),
            otp_code=event.otp_ref,
            tenant_id=event.tenant_id,
            expires_minutes=10,
        )

    async def _handle_email_verification(self, payload: dict) -> None:
        event = EmailVerificationSentEvent.model_validate(payload)
        await self.email_service.send_otp_email(
            user_id=event.user_id,
            email=str(event.email),
            otp_code=event.verification_ref,
            tenant_id=event.tenant_id,
            expires_minutes=10,
        )

    async def _handle_user_created(self, payload: dict) -> None:
        event = UserCreatedEvent.model_validate(payload)
        logger.info("User created %s — welcome email sent after verification", event.user_id)

    async def _handle_user_verified(self, payload: dict) -> None:
        event = UserVerifiedEvent.model_validate(payload)
        full_name = payload.get("full_name", "")
        await self.email_service.send_welcome_email(
            user_id=event.user_id,
            email=str(event.email),
            full_name=full_name,
            tenant_id=event.tenant_id,
        )

    async def _handle_user_verified_legacy(self, payload: dict) -> None:
        event = LegacyUserVerifiedEvent.model_validate(payload)
        await self.email_service.send_welcome_email(
            user_id=event.user_id,
            email=str(event.email),
            full_name=payload.get("full_name", ""),
            tenant_id=event.tenant_id,
        )

    async def _handle_forgot_password(self, payload: dict) -> None:
        event = ForgotPasswordEvent.model_validate(payload)
        await self.email_service.send_password_reset_email(
            user_id=event.user_id,
            email=str(event.email),
            reset_token=event.reset_token_ref,
            expires_at=event.expires_at,
            tenant_id=event.tenant_id,
        )

    async def _handle_password_reset(self, payload: dict) -> None:
        event = PasswordResetRequestedEvent.model_validate(payload)
        await self.email_service.send_password_reset_email(
            user_id=event.user_id,
            email=str(event.email),
            reset_token=event.reset_token_ref,
            expires_at=event.expires_at,
            tenant_id=event.tenant_id,
        )

    async def _handle_document_index_completed(self, payload: dict) -> None:
        from models.notification_models import NotificationChannel
        from services.notification_service import NotificationService

        event = DocumentIndexCompletedEvent.model_validate(payload)
        user_id = payload.get("user_id")
        if not user_id:
            return
        svc = NotificationService()
        await svc.send_notification(
            user_id=UUID(user_id) if isinstance(user_id, str) else user_id,
            tenant_id=event.tenant_id,
            channel=NotificationChannel.IN_APP,
            title="Document Indexed",
            body=f"Document {event.document_id} indexed ({event.chunk_count} chunks).",
        )

    async def _handle_document_index_failed(self, payload: dict) -> None:
        from models.notification_models import NotificationChannel
        from services.notification_service import NotificationService

        event = DocumentIndexFailedEvent.model_validate(payload)
        user_id = payload.get("user_id")
        if not user_id:
            return
        svc = NotificationService()
        await svc.send_notification(
            user_id=UUID(user_id) if isinstance(user_id, str) else user_id,
            tenant_id=event.tenant_id,
            channel=NotificationChannel.IN_APP,
            title="Document Index Failed",
            body=f"Indexing failed for {event.document_id}: {event.error_code}",
        )

    async def _handle_role_changed(self, payload: dict) -> None:
        from models.notification_models import NotificationChannel
        from services.notification_service import NotificationService

        event = UserRoleChangedEvent.model_validate(payload)
        svc = NotificationService()
        await svc.send_notification(
            user_id=event.user_id,
            tenant_id=event.tenant_id,
            channel=NotificationChannel.IN_APP,
            title="Role Updated",
            body=f"Your role has been changed to {event.new_role}.",
        )
