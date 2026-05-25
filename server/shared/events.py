import json
import logging
import asyncio
from typing import Callable, Awaitable

import aio_pika
from aio_pika import ExchangeType

from shared.config import RABBITMQ_URL

logger = logging.getLogger("events")

EXCHANGE_NAME = "office_supply_events"


async def _get_connection(retries: int = 5, delay: float = 3.0) -> aio_pika.abc.AbstractRobustConnection:
    for attempt in range(1, retries + 1):
        try:
            return await aio_pika.connect_robust(RABBITMQ_URL)
        except Exception as exc:
            logger.warning("RabbitMQ connection attempt %d/%d failed: %s", attempt, retries, exc)
            if attempt == retries:
                raise
            await asyncio.sleep(delay)


async def publish_event(routing_key: str, payload: dict) -> None:
    connection = await _get_connection()
    async with connection:
        channel = await connection.channel()
        exchange = await channel.declare_exchange(EXCHANGE_NAME, ExchangeType.TOPIC, durable=True)
        message = aio_pika.Message(
            body=json.dumps(payload).encode(),
            content_type="application/json",
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
        )
        await exchange.publish(message, routing_key=routing_key)
        logger.info("Published event %s: %s", routing_key, payload)


async def consume_events(
    queue_name: str,
    routing_keys: list[str],
    handler: Callable[[str, dict], Awaitable[None]],
) -> None:
    connection = await _get_connection()
    channel = await connection.channel()
    await channel.set_qos(prefetch_count=10)
    exchange = await channel.declare_exchange(EXCHANGE_NAME, ExchangeType.TOPIC, durable=True)
    queue = await channel.declare_queue(queue_name, durable=True)
    for key in routing_keys:
        await queue.bind(exchange, routing_key=key)

    async with queue.iterator() as queue_iter:
        async for message in queue_iter:
            async with message.process():
                try:
                    body = json.loads(message.body.decode())
                    routing_key = message.routing_key or ""
                    logger.info("Received event %s: %s", routing_key, body)
                    await handler(routing_key, body)
                except Exception:
                    logger.exception("Error handling event %s", message.routing_key)
