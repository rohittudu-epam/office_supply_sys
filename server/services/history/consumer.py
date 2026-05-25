import logging
import asyncio

from services.history.database import get_session
from services.history.service import record_event
from shared.events import consume_events

logger = logging.getLogger("history.consumer")

_processed: set[str] = set()


async def handle_event(routing_key: str, body: dict) -> None:
    idempotency_key = f"{routing_key}:{body.get('request_id', '')}"
    if idempotency_key in _processed:
        logger.info("Skipping duplicate event %s", idempotency_key)
        return
    _processed.add(idempotency_key)

    logger.info("Recording history for event %s", routing_key)
    async with get_session() as session:
        await record_event(session, routing_key, body)


async def start_consumer() -> None:
    logger.info("Starting history consumer...")
    await consume_events(
        queue_name="history_queue",
        routing_keys=["request.created", "request.approved", "request.rejected", "inventory.updated"],
        handler=handle_event,
    )


if __name__ == "__main__":
    asyncio.run(start_consumer())
