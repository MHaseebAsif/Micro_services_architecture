import json
from collections.abc import Awaitable, Callable

import aio_pika

from configs.rabbitmq import get_channel
from shared.constants.exchanges import EXCHANGE_EVENTS
from shared.constants.queues import queue_name


async def setup_consumer(
    routing_key: str,
    consumer_name: str,
    handler: Callable[[dict], Awaitable[None]],
) -> None:
    channel = get_channel()
    exchange = await channel.declare_exchange(EXCHANGE_EVENTS, aio_pika.ExchangeType.TOPIC, durable=True)
    queue = await channel.declare_queue(queue_name(consumer_name, routing_key), durable=True)
    await queue.bind(exchange, routing_key=routing_key)

    async def on_message(message: aio_pika.IncomingMessage) -> None:
        async with message.process():
            payload = json.loads(message.body.decode())
            await handler(payload)

    await queue.consume(on_message)
