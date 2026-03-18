from fastapi import APIRouter, Depends
from src.presentation.routers.weather.queries.get import WeatherGetQuery
from src.domain.dtos import WeatherDTO, WeatherUpdateDTO
from src.domain.services.weather import WeatherService
from src.presentation.di.weather.weather_service import get_weather_service

router = APIRouter(prefix="/weather")


@router.get(
    "",
    response_model=WeatherDTO,
    status_code=200,
    summary="Get weather record",
    description="Get weather with lon/lat or city/country.",
)
async def get_weather(
    query: WeatherGetQuery = Depends(),
    service: WeatherService = Depends(get_weather_service),
) -> WeatherDTO:
    return await service.get_weather(
        lon=query.lon, lat=query.lat, city=query.city, country=query.country
    )


@router.put(
    "",
    response_model=WeatherUpdateDTO,
    status_code=200,
    summary="Change weather record",
    description="Change any field in weather record",
)
async def put_weather(
    request: WeatherUpdateDTO, service: WeatherService = Depends(get_weather_service)
) -> WeatherUpdateDTO:
    return await service.update_weather(request)


@router.post(
    "",
    response_model=WeatherDTO,
    status_code=201,
    summary="Create weather record",
    description="Create a weather record",
)
async def post_weather(
    request: WeatherDTO, service: WeatherService = Depends(get_weather_service)
) -> WeatherDTO:
    return await service.add_weather(request)


@router.delete(
    "",
    status_code=204,
    summary="Delete weather record",
    description="Delete a weather record with id",
)
async def delete_weather(
    id: int, service: WeatherService = Depends(get_weather_service)
):
    await service.delete_weather(id)
