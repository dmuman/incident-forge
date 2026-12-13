from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)


def create_engine(database_url: str, echo: bool = False) -> AsyncEngine:
    """
    Creates a shared engine.
    """
    return create_async_engine(
        url=database_url, echo=echo, pool_size=10, max_overflow=20, pool_pre_ping=True
    )


def create_session_factory(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    """
    A factory for sessions.
    """
    return async_sessionmaker(engine, expire_on_commit=False)
