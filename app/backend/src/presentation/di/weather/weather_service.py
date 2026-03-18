from src.presentation.di.uow.uow import get_uow
from src.presentation.di.weather.weather_http import get_weather_client
from src.domain.services.weather import WeatherService
from src.domain.repositories.weather import IWeatherInterface
from src.domain.uow.uow import IUnitOfWork
from fastapi import Depends


def get_weather_service(
    uow_alchemy: IUnitOfWork = Depends(get_uow),
    weather_client: IWeatherInterface = Depends(get_weather_client),
) -> WeatherService:
    return WeatherService(uow=uow_alchemy, http_client=weather_client)
