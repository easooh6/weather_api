from abc import ABC, abstractmethod
from src.domain.entities import WeatherData, WeatherUpdateData


class IWeatherInterface(ABC):

    @abstractmethod
    async def get(
        self,
        country: str | None,
        city: str | None,
        latitude: float | None,
        longitude: float | None,
    ) -> WeatherData | None:
        pass

    @abstractmethod
    async def add(self, data: WeatherData) -> WeatherData:
        pass

    @abstractmethod
    async def update_by_city_country(
        self, data: WeatherUpdateData
    ) -> WeatherData | None:
        pass

    @abstractmethod
    async def list_batch(self, limit: int, offset: int = 0) -> list[WeatherData]:
        pass

    @abstractmethod
    async def delete(self, id: int) -> bool:
        pass
