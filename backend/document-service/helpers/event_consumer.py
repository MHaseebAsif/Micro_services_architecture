import asyncio
import json
import logging

import aio_pika

from configs.rabbitmq import get_channel
from models.document_models import Document, DocumentStatus
from shared.constants.exchanges import EXCHANGE_EVENTS
from shared.constants.queues import queue_name
from shared.events.document_events import DocumentIndexCompletedEvent, DocumentIndexFailedEvent

logger = logging.getLogger(__name__)

CONSUMER_NAME = "document-service"
INDEX_EVENTS = ("document.index_completed", "document.index_failed")


async def _handle_message(message: aio_pika.IncomingMessage) -> None:
    async with message.process():
        payload = json.loads(message.body.decode())
        event_type = payload.get("event_type")

        if event_type == "document.index_completed":
            event = DocumentIndexCompletedEvent.model_validate(payload)
            updated = await Document.filter(id=event.document_id).update(status=DocumentStatus.INDEXED)
            if updated:
                logger.info("Document %s indexed", event.document_id)
            return

        if event_type == "document.index_failed":
            event = DocumentIndexFailedEvent.model_validate(payload)
            updated = await Document.filter(id=event.document_id).update(status=DocumentStatus.FAILED)
            if updated:
                logger.warning("Document %s indexing failed: %s", event.document_id, event.error_code)


async def start_event_consumer() -> None:
    channel = get_channel()
    await channel.set_qos(prefetch_count=10)
    exchange = await channel.declare_exchange(EXCHANGE_EVENTS, aio_pika.ExchangeType.TOPIC, durable=True)

    for routing_key in INDEX_EVENTS:
        queue = await channel.declare_queue(
            queue_name(CONSUMER_NAME, routing_key),
            durable=True,
        )
        await queue.bind(exchange, routing_key=routing_key)
        await queue.consume(_handle_message)
        logger.info("Consuming %s on %s", routing_key, queue.name)

    await asyncio.Future()
