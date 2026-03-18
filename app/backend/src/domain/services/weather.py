import asyncio
import logging

from src.domain.clients.weather import IHttpWeatherInterface
from src.domain.uow.uow import IUnitOfWork
from src.domain.entities import WeatherData, APIWeatherData, WeatherUpdateData
from src.domain.dtos import WeatherDTO, WeatherUpdateDTO
from src.domain.exceptions import (
    InvalidDataException,
    RecordNotFound,
    GeoNotFoundException,
    RecordAlreadyExists,
)


class WeatherService:
    logger = logging.getLogger("app")

    def __init__(self, uow: IUnitOfWork, http_client: IHttpWeatherInterface):
        self.db = uow
        self.http_client = http_client

    @staticmethod
    def _api_data_to_dto(
        entity: APIWeatherData,
        city: str,
        country: str,
        id: int | None = None,
    ) -> WeatherDTO:
        return WeatherDTO(
            id=id,
            city=city,
            country=country,
            latitude=entity.latitude,
            longitude=entity.longitude,
            temperature=entity.temperature,
            humidity=entity.humidity,
            pressure=entity.pressure,
        )

    @staticmethod
    def _entity_to_dto(entity: WeatherData) -> WeatherDTO:
        return WeatherDTO(
            id=entity.id,
            city=entity.city,
            country=entity.country,
            latitude=entity.latitude,
            longitude=entity.longitude,
            temperature=entity.temperature,
            humidity=entity.humidity,
            pressure=entity.pressure,
        )

    async def get_weather(
        self,
        lon: float | None = None,
        lat: float | None = None,
        city: str | None = None,
        country: str | None = None,
    ) -> WeatherDTO:
        self.logger.debug(
            "Get weather request: lon=%s lat=%s city=%s country=%s",
            lon,
            lat,
            city,
            country,
        )
        if lon is not None and lat is not None:
            return await self._get_weather_by_coordinates(lon, lat, city, country)

        if city and country:
            return await self._get_weather_by_city(city, country)

        raise InvalidDataException("Invalid request params")

    async def _get_weather_by_coordinates(
        self,
        lon: float,
        lat: float,
        city: str | None = None,
        country: str | None = None,
    ) -> WeatherDTO:
        cached_data = await self.db.weather.get(
            country=None, city=None, latitude=lat, longitude=lon
        )
        if cached_data:
            self.logger.debug(
                "Weather cache hit by coordinates: lat=%s lon=%s", lat, lon
            )
            return self._entity_to_dto(cached_data)

        api_data = await self.http_client.get_city_info(lat=lat, lon=lon)
        if not api_data:
            raise InvalidDataException(
                "Weather API returned empty data for coordinates"
            )

        if not city or not country:
            try:
                city_country = await self.http_client.get_city_reverse(lat, lon)
            except GeoNotFoundException as exc:
                raise InvalidDataException(
                    "City/country not found for coordinates"
                ) from exc

            if city_country and len(city_country) >= 2:
                city = city_country[0] or city
                country = city_country[1] or country

        if not city or not country:
            raise InvalidDataException(
                "City and country are required for saving weather by coordinates"
            )

        weather_entity = WeatherData(
            city=city,
            country=country,
            latitude=lat,
            longitude=lon,
            temperature=api_data.temperature,
            humidity=api_data.humidity,
            pressure=api_data.pressure,
        )
        record = await self.db.weather.add(weather_entity)
        self.logger.info(
            "Weather record created by coordinates: id=%s city=%s country=%s",
            record.id,
            city,
            country,
        )

        return self._api_data_to_dto(api_data, city, country, id=record.id)

    async def _get_weather_by_city(self, city: str, country: str) -> WeatherDTO:
        cached_data = await self.db.weather.get(
            country=country, city=city, latitude=None, longitude=None
        )
        if cached_data:
            self.logger.debug(
                "Weather cache hit by city-country: city=%s country=%s", city, country
            )
            return self._entity_to_dto(cached_data)

        lat_lon = await self.http_client.get_city_direct(city, country)
        if not lat_lon or len(lat_lon) < 2:
            raise InvalidDataException("City coordinates not found")

        lat, lon = lat_lon[0], lat_lon[1]

        api_data = await self.http_client.get_city_info(lat=lat, lon=lon)
        if not api_data:
            raise InvalidDataException("Weather API returned empty data for city")

        weather_entity = WeatherData(
            city=city,
            country=country,
            latitude=lat,
            longitude=lon,
            temperature=api_data.temperature,
            humidity=api_data.humidity,
            pressure=api_data.pressure,
        )
        record = await self.db.weather.add(weather_entity)
        self.logger.info(
            "Weather record created by city-country: id=%s city=%s country=%s",
            record.id,
            city,
            country,
        )

        return self._api_data_to_dto(api_data, city, country, id=record.id)

    async def add_weather(self, dto: WeatherDTO) -> WeatherDTO:
        self.logger.debug(
            "Manual weather create request: city=%s country=%s", dto.city, dto.country
        )

        entity = WeatherData(**dto.model_dump())

        record = await self.db.weather.add(entity)
        self.logger.info(
            "Manual weather record created: id=%s city=%s country=%s",
            record.id,
            record.city,
            record.country,
        )

        return self._entity_to_dto(record)

    async def update_weather(self, dto: WeatherUpdateDTO) -> WeatherUpdateDTO:
        self.logger.debug(
            "Weather update request: city=%s country=%s", dto.city, dto.country
        )

        update_entity = WeatherUpdateData(**dto.model_dump())

        entity = await self.db.weather.update_by_city_country(update_entity)

        if entity is None:
            self.logger.warning(
                "Weather update target not found: city=%s country=%s",
                dto.city,
                dto.country,
            )
            raise RecordNotFound

        self.logger.info(
            "Weather updated: id=%s city=%s country=%s",
            entity.id,
            entity.city,
            entity.country,
        )
        return self._entity_to_dto(entity)

    async def delete_weather(self, id: int) -> bool:
        self.logger.debug("Weather delete request: id=%s", id)

        result = await self.db.weather.delete(id)

        if not result:
            self.logger.warning("Weather delete target not found: id=%s", id)
            raise RecordNotFound

        self.logger.info("Weather deleted: id=%s", id)

        return result

    async def refresh_weather_batch(
        self,
        limit: int,
        offset: int = 0,
        request_delay_seconds: float = 0.0,
    ) -> tuple[int, int, int]:
        records = await self.db.weather.list_batch(limit=limit, offset=offset)

        if not records:
            return 0, 0, 0

        updated = 0
        failed = 0

        for record in records:
            try:
                api_data = await self.http_client.get_city_info(
                    lat=record.latitude,
                    lon=record.longitude,
                )
            except Exception:
                self.logger.exception(
                    "Weather batch API fetch failed: id=%s city=%s country=%s",
                    record.id,
                    record.city,
                    record.country,
                )
                failed += 1
                continue

            update_data = WeatherUpdateData(
                city=record.city,
                country=record.country,
                latitude=api_data.latitude,
                longitude=api_data.longitude,
                temperature=api_data.temperature,
                humidity=api_data.humidity,
                pressure=api_data.pressure,
            )
            entity = await self.db.weather.update_by_city_country(update_data)
            if entity is None:
                self.logger.warning(
                    "Weather batch update target missing: city=%s country=%s",
                    record.city,
                    record.country,
                )
                failed += 1
                continue
            updated += 1

            if request_delay_seconds > 0:
                await asyncio.sleep(request_delay_seconds)

        self.logger.info(
            "Weather batch processed: offset=%s scanned=%s updated=%s failed=%s",
            offset,
            len(records),
            updated,
            failed,
        )
        return len(records), updated, failed
