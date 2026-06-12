import asyncio
import json
import logging
from typing import Any

import aio_pika

from configs.rabbitmq import get_channel
from configs.settings import settings
from services.event_handler_service import EventHandlerService
from shared.constants.exchanges import EXCHANGE_EVENTS
from shared.constants.notification_queues import NOTIFICATION_EVENTS
from shared.constants.queues import queue_name

logger = logging.getLogger(__name__)

_event_handler = EventHandlerService()
_consumer_tasks: list[asyncio.Task] = []


async def start_event_consumers() -> None:
    global _consumer_tasks
    channel = get_channel()
    exchange = await channel.declare_exchange(EXCHANGE_EVENTS, aio_pika.ExchangeType.TOPIC, durable=True)

    for routing_key in NOTIFICATION_EVENTS:
        queue = await channel.declare_queue(
            queue_name(settings.consumer_name, routing_key),
            passive=True,
        )

        async def _consume(q: aio_pika.Queue = queue, rk: str = routing_key) -> None:
            async with q.iterator() as iterator:
                async for message in iterator:
                    async with message.process(requeue=True):
                        try:
                            payload: dict[str, Any] = json.loads(message.body.decode())
                            event_type = payload.get("event_type", rk)
                            await _event_handler.handle_event(event_type, payload)
                        except Exception:
                            logger.exception("Error processing %s", q.name)
                            raise

        task = asyncio.create_task(_consume())
        _consumer_tasks.append(task)
        logger.info("Consumer started: %s -> %s", routing_key, queue.name)


async def stop_event_consumers() -> None:
    global _consumer_tasks
    for task in _consumer_tasks:
        task.cancel()
    if _consumer_tasks:
        await asyncio.gather(*_consumer_tasks, return_exceptions=True)
    _consumer_tasks.clear()


async def setup_event_consumers() -> None:
    await start_event_consumers()
