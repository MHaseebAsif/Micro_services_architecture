from datetime import datetime
from uuid import UUID

from configs.settings import settings
from helpers.email_helper import EmailHelper
from helpers.template_defaults import (
    OTP_EMAIL_BODY,
    OTP_EMAIL_SUBJECT,
    PASSWORD_RESET_BODY,
    PASSWORD_RESET_SUBJECT,
    WELCOME_EMAIL_BODY,
    WELCOME_EMAIL_SUBJECT,
)
from models.notification_models import NotificationChannel
from services.notification_service import NotificationService
from services.template_service import TemplateService


class EmailService:
    """High-level email flows: OTP, welcome, password reset."""

    def __init__(self) -> None:
        self.email_helper = EmailHelper()
        self.notification_service = NotificationService()
        self.template_service = TemplateService()

    async def send_otp_email(
        self,
        *,
        user_id: UUID,
        email: str,
        otp_code: str,
        tenant_id: UUID | None = None,
        full_name: str = "",
        expires_minutes: int = 10,
    ) -> None:
        context = {
            "full_name": full_name or email,
            "otp_code": otp_code,
            "email": email,
            "expires_minutes": str(expires_minutes),
        }
        subject, body = await self._render(
            "otp_email",
            context,
            default_subject=OTP_EMAIL_SUBJECT,
            default_body=OTP_EMAIL_BODY,
        )
        await self.email_helper.send(email, subject, body)
        await self.notification_service.send_notification(
            user_id=user_id,
            tenant_id=tenant_id,
            channel=NotificationChannel.EMAIL,
            title=subject,
            body=body,
        )

    async def send_welcome_email(
        self,
        *,
        user_id: UUID,
        email: str,
        full_name: str = "",
        tenant_id: UUID | None = None,
    ) -> None:
        context = {
            "full_name": full_name or email,
            "email": email,
            "app_url": settings.app_base_url,
        }
        subject, body = await self._render(
            "welcome_email",
            context,
            default_subject=WELCOME_EMAIL_SUBJECT,
            default_body=WELCOME_EMAIL_BODY,
        )
        await self.email_helper.send(email, subject, body)
        await self.notification_service.send_notification(
            user_id=user_id,
            tenant_id=tenant_id,
            channel=NotificationChannel.EMAIL,
            title=subject,
            body=body,
        )

    async def send_password_reset_email(
        self,
        *,
        user_id: UUID,
        email: str,
        reset_token: str,
        expires_at: datetime,
        tenant_id: UUID | None = None,
    ) -> None:
        reset_url = f"{settings.app_base_url}/api/auth/reset-password?token={reset_token}"
        context = {
            "email": email,
            "reset_token": reset_token,
            "reset_url": reset_url,
            "expires_at": expires_at.isoformat(),
        }
        subject, body = await self._render(
            "password_reset_email",
            context,
            default_subject=PASSWORD_RESET_SUBJECT,
            default_body=PASSWORD_RESET_BODY,
        )
        await self.email_helper.send(email, subject, body)
        await self.notification_service.send_notification(
            user_id=user_id,
            tenant_id=tenant_id,
            channel=NotificationChannel.EMAIL,
            title=subject,
            body=body,
        )

    async def _render(
        self,
        template_name: str,
        context: dict[str, str],
        *,
        default_subject: str,
        default_body: str,
    ) -> tuple[str, str]:
        template = await self.template_service.get_template_by_name(template_name)
        if template is None:
            subject = default_subject
            body = default_body
            for key, value in context.items():
                subject = subject.replace("{" + key + "}", value)
                body = body.replace("{" + key + "}", value)
            return subject, body
        return self.template_service.render_template(template, context)
