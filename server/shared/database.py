from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession


def get_engine(database_url: str):
    url = database_url.replace("postgresql://", "postgresql+asyncpg://")
    return create_async_engine(url, pool_size=5, max_overflow=10)


def get_session_factory(engine) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(engine, expire_on_commit=False)
