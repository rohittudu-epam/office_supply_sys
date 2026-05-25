import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from services.request.models import SupplyRequest, RequestStatus
from services.request.schemas import CreateRequest
from shared.events import publish_event


async def create_supply_request(session: AsyncSession, employee_id: uuid.UUID, data: CreateRequest) -> SupplyRequest:
    request = SupplyRequest(
        employee_id=employee_id,
        item_name=data.item_name,
        quantity=data.quantity,
        remarks=data.remarks,
    )
    session.add(request)
    await session.commit()
    await session.refresh(request)

    await publish_event("request.created", {
        "request_id": str(request.id),
        "employee_id": str(request.employee_id),
        "item_name": request.item_name,
        "quantity": request.quantity,
        "remarks": request.remarks,
        "status": request.status.value,
        "created_at": request.created_at.isoformat(),
    })

    return request


async def get_requests_by_employee(session: AsyncSession, employee_id: uuid.UUID) -> list[SupplyRequest]:
    result = await session.execute(
        select(SupplyRequest)
        .where(SupplyRequest.employee_id == employee_id)
        .order_by(SupplyRequest.created_at.desc())
    )
    return list(result.scalars().all())


async def get_all_requests(session: AsyncSession) -> list[SupplyRequest]:
    result = await session.execute(
        select(SupplyRequest).order_by(SupplyRequest.created_at.desc())
    )
    return list(result.scalars().all())


async def approve_request(session: AsyncSession, request_id: uuid.UUID, admin_id: uuid.UUID) -> SupplyRequest:
    result = await session.execute(select(SupplyRequest).where(SupplyRequest.id == request_id))
    request = result.scalar_one_or_none()
    if not request:
        raise ValueError("Request not found")
    if request.status != RequestStatus.PENDING:
        raise ValueError("Request is not in PENDING status")

    request.status = RequestStatus.APPROVED
    request.reviewed_by = admin_id
    await session.commit()
    await session.refresh(request)

    await publish_event("request.approved", {
        "request_id": str(request.id),
        "employee_id": str(request.employee_id),
        "item_name": request.item_name,
        "quantity": request.quantity,
        "reviewed_by": str(admin_id),
        "status": request.status.value,
        "updated_at": request.updated_at.isoformat(),
    })

    return request


async def reject_request(
    session: AsyncSession, request_id: uuid.UUID, admin_id: uuid.UUID, reason: str | None
) -> SupplyRequest:
    result = await session.execute(select(SupplyRequest).where(SupplyRequest.id == request_id))
    request = result.scalar_one_or_none()
    if not request:
        raise ValueError("Request not found")
    if request.status != RequestStatus.PENDING:
        raise ValueError("Request is not in PENDING status")

    request.status = RequestStatus.REJECTED
    request.reviewed_by = admin_id
    request.rejection_reason = reason
    await session.commit()
    await session.refresh(request)

    await publish_event("request.rejected", {
        "request_id": str(request.id),
        "employee_id": str(request.employee_id),
        "item_name": request.item_name,
        "quantity": request.quantity,
        "rejection_reason": reason,
        "reviewed_by": str(admin_id),
        "status": request.status.value,
        "updated_at": request.updated_at.isoformat(),
    })

    return request
