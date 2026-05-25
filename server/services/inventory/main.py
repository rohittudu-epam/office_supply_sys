import logging
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from services.inventory.routes import router
from services.inventory.models import Base
from services.inventory.database import engine
from services.inventory.consumer import start_consumer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("inventory")


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    task = asyncio.create_task(start_consumer())
    yield
    task.cancel()
    await engine.dispose()


app = FastAPI(title="Inventory Service", lifespan=lifespan)
app.include_router(router)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "inventory"}
