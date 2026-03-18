from collections.abc import AsyncGenerator
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from src.domain.repositories.weather import IWeatherInterface
from src.presentation.di.db import get_db_session
from src.infrastructure.uow.uow import SQLAlchemyUnitOfWork
from src.domain.uow.uow import IUnitOfWork
from src.presentation.di.weather.weather_repo import get_weather_repo
import logging

logger = logging.getLogger("db")


async def get_uow(
    session: AsyncSession = Depends(get_db_session),
    weather: IWeatherInterface = Depends(get_weather_repo),
) -> AsyncGenerator[IUnitOfWork, None]:
    uow = SQLAlchemyUnitOfWork(session=session, weather=weather)
    try:
        yield uow
        await uow.commit()
        logger.debug("Database session committed successfully")
    except Exception as e:
        await uow.rollback()
        logger.error("Database session rollback due to error: %s", str(e))
        raise
    finally:
        logger.debug("Database session closed")
        pass
