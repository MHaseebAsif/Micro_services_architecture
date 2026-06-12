import logging
from typing import Any

logger = logging.getLogger(__name__)


class EventHandlerService:
    """Auth-service inbound event handlers (audit / side-effects)."""

    async def handle_user_created(self, routing_key: str, payload: dict[str, Any]) -> None:
        logger.info("Received %s for user_id=%s", routing_key, payload.get("user_id"))

    async def handle_user_verified(self, routing_key: str, payload: dict[str, Any]) -> None:
        logger.info("Received %s for user_id=%s", routing_key, payload.get("user_id"))

    async def handle_forgot_password(self, routing_key: str, payload: dict[str, Any]) -> None:
        logger.info("Received %s for user_id=%s", routing_key, payload.get("user_id"))

    async def handle_password_changed(self, routing_key: str, payload: dict[str, Any]) -> None:
        logger.info("Received %s for user_id=%s", routing_key, payload.get("user_id"))
