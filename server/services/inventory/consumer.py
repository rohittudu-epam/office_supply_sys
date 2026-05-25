import logging
import asyncio

from services.inventory.database import get_session
from services.inventory.service import deduct_stock
from shared.events import consume_events

logger = logging.getLogger("inventory.consumer")

_processed_ids: set[str] = set()


async def handle_event(routing_key: str, body: dict) -> None:
    request_id = body.get("request_id", "")

    if routing_key == "request.approved":
        if request_id in _processed_ids:
            logger.info("Skipping already processed request %s", request_id)
            return
        _processed_ids.add(request_id)

        item_name = body["item_name"]
        quantity = body["quantity"]
        logger.info("Deducting %d of '%s' for request %s", quantity, item_name, request_id)
        async with get_session() as session:
            try:
                await deduct_stock(session, item_name, quantity)
            except ValueError as e:
                logger.error("Failed to deduct stock: %s", e)


async def start_consumer() -> None:
    logger.info("Starting inventory consumer...")
    await consume_events(
        queue_name="inventory_queue",
        routing_keys=["request.approved"],
        handler=handle_event,
    )


if __name__ == "__main__":
    asyncio.run(start_consumer())
