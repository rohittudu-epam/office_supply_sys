import logging
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from services.history.routes import router
from services.history.models import Base
from services.history.database import engine
from services.history.consumer import start_consumer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("history")


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    task = asyncio.create_task(start_consumer())
    yield
    task.cancel()
    await engine.dispose()


app = FastAPI(title="History Service", lifespan=lifespan)
app.include_router(router)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "history"}
