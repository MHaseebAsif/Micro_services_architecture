import json
import logging

import aio_pika

from configs.rabbitmq import get_channel
from shared.constants.exchanges import EXCHANGE_EVENTS
from shared.events.base import BaseEvent

logger = logging.getLogger(__name__)


async def publish_event(routing_key: str, event: BaseEvent) -> None:
    """Publish a single domain event to the topic exchange."""
    channel = get_channel()
    exchange = await channel.declare_exchange(
        EXCHANGE_EVENTS,
        aio_pika.ExchangeType.TOPIC,
        durable=True,
    )
    body = json.dumps(event.model_dump(mode="json")).encode()
    message = aio_pika.Message(
        body=body,
        content_type="application/json",
        delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
        message_id=str(event.event_id),
        headers={"event_type": event.event_type},
    )
    await exchange.publish(message, routing_key=routing_key)
    logger.info("Published event %s [%s]", event.event_type, routing_key)


async def publish_events(events: list[tuple[str, BaseEvent]]) -> None:
    """Publish multiple events atomically (best-effort sequential)."""
    for routing_key, event in events:
        await publish_event(routing_key, event)
