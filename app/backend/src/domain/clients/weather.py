from abc import ABC, abstractmethod
from src.domain.entities import APIWeatherData


class IHttpWeatherInterface(ABC):

    @abstractmethod
    async def get_city_direct(
        self, city: str, country_code: str, limit: int = 1
    ) -> tuple[float | None, float | None]:
        pass

    @abstractmethod
    async def get_city_info(self, lat: float, lon: float) -> APIWeatherData:
        pass

    async def get_city_reverse(
        self, lat: float, lon: float
    ) -> tuple[str | None, str | None]:
        pass
