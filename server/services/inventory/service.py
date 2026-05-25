import logging

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from services.inventory.models import InventoryItem
from services.inventory.schemas import CreateInventoryItem
from shared.events import publish_event

logger = logging.getLogger("inventory.service")


async def list_inventory(session: AsyncSession) -> list[InventoryItem]:
    result = await session.execute(select(InventoryItem).order_by(InventoryItem.item_name))
    return list(result.scalars().all())


async def create_item(session: AsyncSession, data: CreateInventoryItem) -> InventoryItem:
    existing = await session.execute(
        select(InventoryItem).where(InventoryItem.item_name == data.item_name)
    )
    if existing.scalar_one_or_none():
        raise ValueError("Item already exists")
    item = InventoryItem(item_name=data.item_name, quantity=data.quantity)
    session.add(item)
    await session.commit()
    await session.refresh(item)
    return item


async def update_stock(session: AsyncSession, item_name: str, quantity: int) -> InventoryItem:
    result = await session.execute(
        select(InventoryItem).where(InventoryItem.item_name == item_name)
    )
    item = result.scalar_one_or_none()
    if not item:
        raise ValueError(f"Item '{item_name}' not found in inventory")
    item.quantity = quantity
    await session.commit()
    await session.refresh(item)
    return item


async def deduct_stock(session: AsyncSession, item_name: str, quantity: int) -> InventoryItem:
    result = await session.execute(
        select(InventoryItem).where(InventoryItem.item_name == item_name).with_for_update()
    )
    item = result.scalar_one_or_none()
    if not item:
        raise ValueError(f"Item '{item_name}' not found in inventory")
    if item.quantity < quantity:
        raise ValueError(f"Insufficient stock for '{item_name}': available={item.quantity}, requested={quantity}")
    item.quantity -= quantity
    await session.commit()
    await session.refresh(item)

    await publish_event("inventory.updated", {
        "item_name": item.item_name,
        "new_quantity": item.quantity,
        "deducted": quantity,
    })

    return item


async def check_stock(session: AsyncSession, item_name: str, quantity: int) -> bool:
    result = await session.execute(
        select(InventoryItem).where(InventoryItem.item_name == item_name)
    )
    item = result.scalar_one_or_none()
    if not item:
        return False
    return item.quantity >= quantity
