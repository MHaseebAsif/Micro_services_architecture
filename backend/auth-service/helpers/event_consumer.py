import asyncio
import json
import logging
from collections.abc import Awaitable, Callable
from typing import Any

import aio_pika

from configs.rabbitmq import get_channel
from configs.settings import settings
from shared.constants.auth_queues import AUTH_QUEUES, AUTH_SERVICE
from shared.constants.exchanges import EXCHANGE_EVENTS
from shared.constants.queues import queue_name

logger = logging.getLogger(__name__)

EventHandler = Callable[[str, dict[str, Any]], Awaitable[None]]

_handlers: dict[str, EventHandler] = {}
_consumer_tasks: list[asyncio.Task] = []


def register_handler(routing_key: str, handler: EventHandler) -> None:
    _handlers[routing_key] = handler


async def _process_message(routing_key: str, message: aio_pika.IncomingMessage) -> None:
    async with message.process(requeue=True):
        payload = json.loads(message.body.decode())
        handler = _handlers.get(routing_key)
        if handler is None:
            logger.warning("No handler for routing key: %s", routing_key)
            return
        await handler(routing_key, payload)


async def start_event_consumers() -> None:
    """Bind auth-service queues and start background consumer tasks."""
    global _consumer_tasks
    channel = get_channel()
    exchange = await channel.declare_exchange(EXCHANGE_EVENTS, aio_pika.ExchangeType.TOPIC, durable=True)

    for routing_key in AUTH_QUEUES:
        if routing_key not in _handlers:
            continue
        queue = await channel.declare_queue(
            queue_name(AUTH_SERVICE, routing_key),
            passive=True,
        )

        async def _consume(q: aio_pika.Queue = queue, rk: str = routing_key) -> None:
            async with q.iterator() as iterator:
                async for message in iterator:
                    try:
                        await _process_message(rk, message)
                    except Exception:
                        logger.exception("Error processing %s", rk)

        task = asyncio.create_task(_consume())
        _consumer_tasks.append(task)
        logger.info("Consumer started for %s", routing_key)


async def stop_event_consumers() -> None:
    global _consumer_tasks
    for task in _consumer_tasks:
        task.cancel()
    if _consumer_tasks:
        await asyncio.gather(*_consumer_tasks, return_exceptions=True)
    _consumer_tasks.clear()
