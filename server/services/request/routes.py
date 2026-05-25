import uuid
from fastapi import APIRouter, HTTPException, status, Header
from typing import Optional

from services.request.schemas import CreateRequest, ApproveRejectRequest, SupplyRequestResponse
from services.request.service import (
    create_supply_request,
    get_requests_by_employee,
    get_all_requests,
    approve_request,
    reject_request,
)
from services.request.database import get_session
from shared.auth import decode_token

router = APIRouter(prefix="/requests", tags=["requests"])


def _get_current_user(authorization: Optional[str]) -> dict:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid token")
    token = authorization.split(" ", 1)[1]
    try:
        return decode_token(token)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")


@router.post("/", response_model=SupplyRequestResponse, status_code=status.HTTP_201_CREATED)
async def create_request(data: CreateRequest, authorization: str = Header()):
    user = _get_current_user(authorization)
    async with get_session() as session:
        req = await create_supply_request(session, uuid.UUID(user["sub"]), data)
        return SupplyRequestResponse.model_validate(req)


@router.get("/my", response_model=list[SupplyRequestResponse])
async def my_requests(authorization: str = Header()):
    user = _get_current_user(authorization)
    async with get_session() as session:
        reqs = await get_requests_by_employee(session, uuid.UUID(user["sub"]))
        return [SupplyRequestResponse.model_validate(r) for r in reqs]


@router.get("/", response_model=list[SupplyRequestResponse])
async def all_requests(authorization: str = Header()):
    user = _get_current_user(authorization)
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    async with get_session() as session:
        reqs = await get_all_requests(session)
        return [SupplyRequestResponse.model_validate(r) for r in reqs]


@router.patch("/{request_id}", response_model=SupplyRequestResponse)
async def review_request(request_id: uuid.UUID, data: ApproveRejectRequest, authorization: str = Header()):
    user = _get_current_user(authorization)
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    async with get_session() as session:
        try:
            if data.action == "approve":
                req = await approve_request(session, request_id, uuid.UUID(user["sub"]))
            else:
                req = await reject_request(session, request_id, uuid.UUID(user["sub"]), data.rejection_reason)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        return SupplyRequestResponse.model_validate(req)
