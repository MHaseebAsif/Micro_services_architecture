import logging
from email.message import EmailMessage

from configs.settings import settings

logger = logging.getLogger(__name__)


class EmailHelper:
    """
    Email transport via SMTP.
    Gmail: set SMTP_PROVIDER=gmail + app password in .env
    Dev:   SMTP_PROVIDER=mailhog (http://localhost:8025)
    """

    async def send(
        self,
        to_email: str,
        subject: str,
        body_text: str,
        *,
        body_html: str | None = None,
    ) -> None:
        message = EmailMessage()
        from_email = settings.resolved_email_from
        message["From"] = f"{settings.email_from_name} <{from_email}>"
        message["To"] = to_email
        message["Subject"] = subject
        message.set_content(body_text)
        if body_html:
            message.add_alternative(body_html, subtype="html")

        if settings.smtp_enabled:
            await self._send_smtp(message)
        else:
            logger.info(
                "[EMAIL/LOG-ONLY] to=%s from=%s subject=%r body=%r",
                to_email,
                from_email,
                subject,
                body_text,
            )

    async def _send_smtp(self, message: EmailMessage) -> None:
        import aiosmtplib

        if not settings.smtp_host:
            raise RuntimeError("SMTP_HOST is not configured")

        if settings.smtp_provider == "gmail" and not settings.smtp_username:
            raise RuntimeError(
                "SMTP_USERNAME is required for Gmail. Use a Google App Password — "
                "https://myaccount.google.com/apppasswords"
            )

        kwargs: dict = {
            "hostname": settings.smtp_host,
            "port": settings.smtp_port,
            "timeout": 30,
        }

        if settings.smtp_username:
            kwargs["username"] = settings.smtp_username
            kwargs["password"] = settings.smtp_password or ""

        # Port 465 = implicit TLS; port 587 = STARTTLS (Gmail default)
        if settings.smtp_use_ssl or settings.smtp_port == 465:
            kwargs["use_tls"] = True
        elif settings.smtp_use_tls or settings.smtp_port == 587:
            kwargs["start_tls"] = True
        else:
            kwargs["start_tls"] = False

        try:
            await aiosmtplib.send(message, **kwargs)
            logger.info(
                "[EMAIL/SMTP] sent to=%s from=%s via %s:%s",
                message["To"],
                settings.resolved_email_from,
                settings.smtp_host,
                settings.smtp_port,
            )
        except Exception as exc:
            logger.exception(
                "[EMAIL/SMTP] FAILED to=%s host=%s:%s error=%s",
                message["To"],
                settings.smtp_host,
                settings.smtp_port,
                exc,
            )
            raise RuntimeError(f"SMTP send failed: {exc}") from exc
