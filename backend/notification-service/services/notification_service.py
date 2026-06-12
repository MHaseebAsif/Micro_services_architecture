import logging
from uuid import UUID

from models.notification_models import (
    DeliveryLog,
    DeliveryStatus,
    Notification,
    NotificationChannel,
    NotificationStatus,
    UserNotificationPref,
)
from shared.events.notification_events import NotificationFailedEvent, NotificationSentEvent
from helpers.event_publisher import publish_event
from shared.exceptions.base_exceptions import NotFoundError

logger = logging.getLogger(__name__)


class NotificationService:
    async def is_channel_enabled(self, user_id: UUID, channel: NotificationChannel) -> bool:
        pref = await UserNotificationPref.get_or_none(user_id=user_id, channel=channel)
        if pref is None:
            return True
        return pref.enabled

    async def send_notification(
        self,
        *,
        user_id: UUID,
        tenant_id: UUID | None,
        channel: NotificationChannel,
        title: str,
        body: str,
    ) -> Notification:
        if not await self.is_channel_enabled(user_id, channel):
            logger.info("Notification skipped: user %s disabled channel %s", user_id, channel)
            notification = await Notification.create(
                user_id=user_id,
                tenant_id=tenant_id,
                channel=channel,
                title=title,
                body=body,
                status=NotificationStatus.SENT,
            )
            return notification

        notification = await Notification.create(
            user_id=user_id,
            tenant_id=tenant_id,
            channel=channel,
            title=title,
            body=body,
            status=NotificationStatus.PENDING,
        )

        attempt = 1
        try:
            if channel == NotificationChannel.EMAIL:
                logger.info(
                    "[MOCK EMAIL] to user=%s subject=%r body=%r",
                    user_id,
                    title,
                    body,
                )
            else:
                logger.info(
                    "[IN-APP] user=%s title=%r body=%r",
                    user_id,
                    title,
                    body,
                )

            notification.status = NotificationStatus.SENT
            await notification.save()

            await DeliveryLog.create(
                notification=notification,
                attempt=attempt,
                status=DeliveryStatus.SUCCESS,
            )

            await publish_event(
                "notification.sent",
                NotificationSentEvent(
                    notification_id=notification.id,
                    channel=channel.value,
                    user_id=user_id,
                    tenant_id=tenant_id,
                ),
            )
        except Exception as exc:
            logger.exception("Failed to send notification %s", notification.id)
            notification.status = NotificationStatus.FAILED
            await notification.save()

            await DeliveryLog.create(
                notification=notification,
                attempt=attempt,
                status=DeliveryStatus.FAILED,
                error_message=str(exc),
            )

            await publish_event(
                "notification.failed",
                NotificationFailedEvent(
                    notification_id=notification.id,
                    error=str(exc),
                    retry_count=attempt,
                    tenant_id=tenant_id,
                ),
            )

        return notification

    async def list_user_notifications(
        self,
        user_id: UUID,
        *,
        unread_only: bool = False,
        limit: int = 50,
        offset: int = 0,
    ) -> list[Notification]:
        query = Notification.filter(user_id=user_id)
        if unread_only:
            query = query.filter(is_read=False)
        return await query.order_by("-created_at").offset(offset).limit(limit)

    async def mark_read(self, user_id: UUID, notification_id: UUID) -> Notification:
        notification = await Notification.get_or_none(id=notification_id, user_id=user_id)
        if notification is None:
            raise NotFoundError("Notification not found")
        notification.is_read = True
        await notification.save()
        return notification
