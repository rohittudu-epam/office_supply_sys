from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from services.history.models import HistoryEntry


async def record_event(session: AsyncSession, event_type: str, data: dict) -> HistoryEntry:
    entry = HistoryEntry(
        request_id=data.get("request_id", ""),
        employee_id=data.get("employee_id", ""),
        item_name=data.get("item_name", ""),
        quantity=data.get("quantity", 0),
        remarks=data.get("remarks"),
        status=data.get("status", ""),
        event_type=event_type,
        rejection_reason=data.get("rejection_reason"),
        reviewed_by=data.get("reviewed_by"),
    )
    session.add(entry)
    await session.commit()
    await session.refresh(entry)
    return entry


async def get_history_by_employee(session: AsyncSession, employee_id: str) -> list[HistoryEntry]:
    result = await session.execute(
        select(HistoryEntry)
        .where(HistoryEntry.employee_id == employee_id)
        .order_by(HistoryEntry.event_timestamp.desc())
    )
    return list(result.scalars().all())


async def get_all_history(session: AsyncSession) -> list[HistoryEntry]:
    result = await session.execute(
        select(HistoryEntry).order_by(HistoryEntry.event_timestamp.desc())
    )
    return list(result.scalars().all())
