from src.infrastructure.db.repositories import WeatherRepository
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends
from src.presentation.di.db import get_db_session


def get_weather_repo(
    client: AsyncSession = Depends(get_db_session),
) -> WeatherRepository:
    return WeatherRepository(client)
