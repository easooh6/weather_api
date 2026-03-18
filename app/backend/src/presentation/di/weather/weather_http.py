from src.infrastructure.http.weather_api import AioHttpWeatherClient
from fastapi import Depends
from aiohttp import ClientSession
from src.presentation.di.http import get_http_client
from src.infrastructure.settings.settings import settings


def get_weather_client(http_client: ClientSession = Depends(get_http_client)):
    return AioHttpWeatherClient(
        client=http_client,
        url=settings.weather.WEATHER_URL,
        api_key=settings.weather.WEATHER_API,
    )
