from fastapi import APIRouter, HTTPException, status, Header
from typing import Optional

from services.inventory.schemas import CreateInventoryItem, UpdateInventoryItem, InventoryItemResponse
from services.inventory.service import list_inventory, create_item, update_stock, check_stock
from services.inventory.database import get_session
from shared.auth import decode_token

router = APIRouter(prefix="/inventory", tags=["inventory"])


def _require_admin(authorization: Optional[str]) -> dict:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid token")
    token = authorization.split(" ", 1)[1]
    try:
        user = decode_token(token)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return user


@router.get("/", response_model=list[InventoryItemResponse])
async def get_inventory(authorization: str = Header()):
    _require_admin(authorization)
    async with get_session() as session:
        items = await list_inventory(session)
        return [InventoryItemResponse.model_validate(i) for i in items]


@router.post("/", response_model=InventoryItemResponse, status_code=status.HTTP_201_CREATED)
async def add_item(data: CreateInventoryItem, authorization: str = Header()):
    _require_admin(authorization)
    async with get_session() as session:
        try:
            item = await create_item(session, data)
        except ValueError as e:
            raise HTTPException(status_code=409, detail=str(e))
        return InventoryItemResponse.model_validate(item)


@router.patch("/{item_name}", response_model=InventoryItemResponse)
async def update_item(item_name: str, data: UpdateInventoryItem, authorization: str = Header()):
    _require_admin(authorization)
    if data.quantity is None:
        raise HTTPException(status_code=400, detail="No fields to update")
    async with get_session() as session:
        try:
            item = await update_stock(session, item_name, data.quantity)
        except ValueError as e:
            raise HTTPException(status_code=404, detail=str(e))
        return InventoryItemResponse.model_validate(item)


@router.get("/check/{item_name}/{quantity}")
async def check_item_stock(item_name: str, quantity: int, authorization: str = Header()):
    _require_admin(authorization)
    async with get_session() as session:
        available = await check_stock(session, item_name, quantity)
        return {"item_name": item_name, "requested": quantity, "available": available}
