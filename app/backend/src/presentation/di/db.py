from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.db.db import get_db_session as _get_db_session


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:

    async for session in _get_db_session():
        yield session
