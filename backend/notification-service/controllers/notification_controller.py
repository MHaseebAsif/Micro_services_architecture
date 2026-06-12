from uuid import uuid4

from fastapi import APIRouter, Depends, status

from helpers.request_context import get_request_context, RequestContext
from schemas.notification_schemas import NotificationResponse, SendTestEmailRequest
from services.email_service import EmailService
from services.notification_service import NotificationService

router = APIRouter(prefix="/api/v1/notifications", tags=["notifications"])
notification_service = NotificationService()
email_service = EmailService()


@router.get("", response_model=list[NotificationResponse])
async def list_notifications(
    ctx: RequestContext = Depends(get_request_context),
    unread_only: bool = False,
    limit: int = 50,
    offset: int = 0,
) -> list[NotificationResponse]:
    if ctx.user_id is None:
        raise _unauthorized()
    items = await notification_service.list_user_notifications(
        ctx.user_id, unread_only=unread_only, limit=limit, offset=offset
    )
    return [
        NotificationResponse(
            id=n.id,
            user_id=n.user_id,
            channel=n.channel,
            title=n.title,
            body=n.body,
            status=n.status,
            is_read=n.is_read,
            created_at=n.created_at.isoformat(),
        )
        for n in items
    ]


@router.patch("/{notification_id}/read", response_model=NotificationResponse)
async def mark_read(
    notification_id: str,
    ctx: RequestContext = Depends(get_request_context),
) -> NotificationResponse:
    if ctx.user_id is None:
        raise _unauthorized()
    from uuid import UUID

    notification = await notification_service.mark_read(ctx.user_id, UUID(notification_id))
    return NotificationResponse(
        id=notification.id,
        user_id=notification.user_id,
        channel=notification.channel,
        title=notification.title,
        body=notification.body,
        status=notification.status,
        is_read=notification.is_read,
        created_at=notification.created_at.isoformat(),
    )


@router.post("/test-email", status_code=status.HTTP_202_ACCEPTED)
async def send_test_email(data: SendTestEmailRequest) -> dict:
    """Dev-only helper to preview email templates."""
    user_id = uuid4()
    if data.template == "otp_email":
        await email_service.send_otp_email(
            user_id=user_id, email=data.email, otp_code="123456"
        )
    elif data.template == "welcome_email":
        await email_service.send_welcome_email(
            user_id=user_id, email=data.email, full_name="Test User"
        )
    elif data.template == "password_reset_email":
        from datetime import UTC, datetime, timedelta

        await email_service.send_password_reset_email(
            user_id=user_id,
            email=data.email,
            reset_token="test-token",
            expires_at=datetime.now(UTC) + timedelta(hours=1),
        )
    else:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail={"code": "INVALID_TEMPLATE", "message": "Unknown template"})
    return {"message": "Test email queued"}


def _unauthorized():
    from fastapi import HTTPException

    return HTTPException(status_code=401, detail={"code": "UNAUTHORIZED", "message": "Unauthorized"})
