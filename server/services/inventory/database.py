from contextlib import asynccontextmanager

from shared.config import DATABASE_URL_INVENTORY
from shared.database import get_engine, get_session_factory

engine = get_engine(DATABASE_URL_INVENTORY)
_SessionFactory = get_session_factory(engine)


@asynccontextmanager
async def get_session():
    async with _SessionFactory() as session:
        yield session
