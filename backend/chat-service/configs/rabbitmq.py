import aio_pika

from configs.settings import settings

rabbitmq_connection: aio_pika.RobustConnection | None = None
rabbitmq_channel: aio_pika.Channel | None = None


async def connect_rabbitmq() -> aio_pika.Channel:
    global rabbitmq_connection, rabbitmq_channel
    rabbitmq_connection = await aio_pika.connect_robust(settings.rabbitmq_url)
    rabbitmq_channel = await rabbitmq_connection.channel()
    return rabbitmq_channel


async def disconnect_rabbitmq() -> None:
    global rabbitmq_connection, rabbitmq_channel
    if rabbitmq_channel:
        await rabbitmq_channel.close()
        rabbitmq_channel = None
    if rabbitmq_connection:
        await rabbitmq_connection.close()
        rabbitmq_connection = None


def get_channel() -> aio_pika.Channel:
    if rabbitmq_channel is None:
        raise RuntimeError("RabbitMQ not connected")
    return rabbitmq_channel
