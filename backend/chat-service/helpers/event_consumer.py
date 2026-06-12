import asyncio
import json
import logging
from collections.abc import Awaitable, Callable

import aio_pika

from configs.rabbitmq import get_channel
from configs.settings import settings
from shared.constants.exchanges import EXCHANGE_EVENTS
from shared.constants.queues import queue_name

logger = logging.getLogger(__name__)

EventHandler = Callable[[dict], Awaitable[None]]

_handlers: dict[str, EventHandler] = {}
_consumer_task: asyncio.Task | None = None


def register_handler(routing_key: str, handler: EventHandler) -> None:
    _handlers[routing_key] = handler


async def _process_message(message: aio_pika.IncomingMessage) -> None:
    async with message.process():
        payload = json.loads(message.body.decode())
        routing_key = message.routing_key or ""
        handler = _handlers.get(routing_key)
        if handler is None:
            logger.warning("No handler for routing key: %s", routing_key)
            return
        await handler(payload)


async def _consume_loop() -> None:
    channel = get_channel()
    exchange = await channel.declare_exchange(EXCHANGE_EVENTS, aio_pika.ExchangeType.TOPIC, durable=True)

    for routing_key in _handlers:
        queue = await channel.declare_queue(
            queue_name(settings.app_name, routing_key),
            durable=True,
        )
        await queue.bind(exchange, routing_key=routing_key)
        await queue.consume(_process_message)

    while True:
        await asyncio.sleep(3600)


async def start_event_consumer() -> None:
    global _consumer_task
    if not _handlers:
        return
    if _consumer_task is not None and not _consumer_task.done():
        return
    _consumer_task = asyncio.create_task(_consume_loop())


async def stop_event_consumer() -> None:
    global _consumer_task
    if _consumer_task is not None:
        _consumer_task.cancel()
        try:
            await _consumer_task
        except asyncio.CancelledError:
            pass
        _consumer_task = None
