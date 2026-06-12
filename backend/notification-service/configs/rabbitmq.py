import logging

import aio_pika

from configs.settings import settings

logger = logging.getLogger(__name__)

rabbitmq_connection: aio_pika.RobustConnection | None = None
rabbitmq_channel: aio_pika.Channel | None = None


async def connect_rabbitmq() -> aio_pika.Channel:
    global rabbitmq_connection, rabbitmq_channel
    rabbitmq_connection = await aio_pika.connect_robust(
        settings.rabbitmq_url,
        client_properties={"connection_name": settings.app_name},
    )
    rabbitmq_channel = await rabbitmq_connection.channel()
    await rabbitmq_channel.set_qos(prefetch_count=settings.rabbitmq_prefetch_count)

    from helpers.rabbitmq_setup import setup_exchanges_and_queues

    await setup_exchanges_and_queues(rabbitmq_channel)
    logger.info("RabbitMQ connected")
    return rabbitmq_channel


async def disconnect_rabbitmq() -> None:
    global rabbitmq_connection, rabbitmq_channel
    if rabbitmq_channel and not rabbitmq_channel.is_closed:
        await rabbitmq_channel.close()
        rabbitmq_channel = None
    if rabbitmq_connection and not rabbitmq_connection.is_closed:
        await rabbitmq_connection.close()
        rabbitmq_connection = None


def get_channel() -> aio_pika.Channel:
    if rabbitmq_channel is None:
        raise RuntimeError("RabbitMQ not connected")
    return rabbitmq_channel
