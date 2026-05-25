from fastapi import APIRouter, HTTPException, Header
from typing import Optional

from services.history.schemas import HistoryEntryResponse
from services.history.service import get_history_by_employee, get_all_history
from services.history.database import get_session
from shared.auth import decode_token

router = APIRouter(prefix="/history", tags=["history"])


def _get_current_user(authorization: Optional[str]) -> dict:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid token")
    token = authorization.split(" ", 1)[1]
    try:
        return decode_token(token)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")


@router.get("/my", response_model=list[HistoryEntryResponse])
async def my_history(authorization: str = Header()):
    user = _get_current_user(authorization)
    async with get_session() as session:
        entries = await get_history_by_employee(session, user["sub"])
        return [HistoryEntryResponse.model_validate(e) for e in entries]


@router.get("/", response_model=list[HistoryEntryResponse])
async def all_history(authorization: str = Header()):
    user = _get_current_user(authorization)
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    async with get_session() as session:
        entries = await get_all_history(session)
        return [HistoryEntryResponse.model_validate(e) for e in entries]
