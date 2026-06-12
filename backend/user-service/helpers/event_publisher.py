import json

import aio_pika

from configs.rabbitmq import get_channel
from shared.constants.exchanges import EXCHANGE_EVENTS
from shared.events.base import BaseEvent


async def publish_event(routing_key: str, event: BaseEvent) -> None:
    channel = get_channel()
    exchange = await channel.declare_exchange(EXCHANGE_EVENTS, aio_pika.ExchangeType.TOPIC, durable=True)
    message = aio_pika.Message(
        body=json.dumps(event.model_dump(mode="json")).encode(),
        content_type="application/json",
        delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
        message_id=str(event.event_id),
    )
    await exchange.publish(message, routing_key=routing_key)
