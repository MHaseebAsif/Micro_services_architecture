import logging

import aio_pika

from shared.constants.auth_queues import AUTH_QUEUES, AUTH_SERVICE
from shared.constants.exchanges import EXCHANGE_EVENTS
from shared.constants.queues import queue_name

logger = logging.getLogger(__name__)


async def setup_exchanges_and_queues(channel: aio_pika.Channel) -> aio_pika.Exchange:
    """
    Declare topic exchange and durable queues for auth-service events.
    Production: idempotent declarations safe to run on every startup.
    """
    exchange = await channel.declare_exchange(
        EXCHANGE_EVENTS,
        aio_pika.ExchangeType.TOPIC,
        durable=True,
    )

    for routing_key in AUTH_QUEUES:
        queue = await channel.declare_queue(
            queue_name(AUTH_SERVICE, routing_key),
            durable=True,
            arguments={
                "x-dead-letter-exchange": EXCHANGE_EVENTS,
                "x-dead-letter-routing-key": f"dlq.{routing_key}",
            },
        )
        await queue.bind(exchange, routing_key=routing_key)
        dlq = await channel.declare_queue(
            queue_name(AUTH_SERVICE, f"dlq.{routing_key}"),
            durable=True,
        )
        await dlq.bind(exchange, routing_key=f"dlq.{routing_key}")
        logger.debug("Declared queue %s bound to %s", queue.name, routing_key)

    return exchange
