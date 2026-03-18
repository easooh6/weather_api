from src.domain.clients import IHttpWeatherInterface
from aiohttp import ClientSession, ClientResponseError
from asyncio import TimeoutError
from src.domain.entities import APIWeatherData
from src.domain.exceptions import (
    GeoNotFoundException,
    WeatherAPIClientException,
    WeatherAPITimeoutException,
)


class AioHttpWeatherClient(IHttpWeatherInterface):

    def __init__(self, client: ClientSession, url: str, api_key: str):
        self.client = client
        self.base_url = url
        self.api_key = api_key

    @staticmethod
    def mapper_weather_geo_json(api_response: dict) -> APIWeatherData:
        current = api_response["main"]

        return APIWeatherData(
            latitude=api_response["coord"]["lat"],
            longitude=api_response["coord"]["lon"],
            temperature=current["temp"],
            humidity=current["humidity"],
            pressure=current["pressure"],
        )

    @staticmethod
    def extract_city_country(geo_json: list[dict]) -> tuple[str | None, str | None]:

        if not geo_json:
            raise GeoNotFoundException

        first = geo_json[0]
        city = first.get("name")
        country = first.get("country")
        return city, country

    @staticmethod
    def extract_coordinates(geo_json: list[dict]) -> tuple[float | None, float | None]:

        if not geo_json:
            return None, None

        first = geo_json[0]
        return first.get("lat"), first.get("lon")

    async def get_city_direct(
        self, city: str, country_code: str, limit: int = 1
    ) -> tuple[float | None, float | None]:

        params = {"q": f"{city},{country_code}", "limit": limit, "appid": self.api_key}

        url = f"{self.base_url}/geo/1.0/direct"

        try:
            async with self.client.get(url, params=params) as response:
                response.raise_for_status()
                data = await response.json()
                result = self.extract_coordinates(data)
                return result
        except ClientResponseError as e:
            raise WeatherAPIClientException(f"Failed to get city direct: {e}") from e
        except TimeoutError as e:
            raise WeatherAPITimeoutException(
                f"Timeout while getting city direct: {e}"
            ) from e

    async def get_city_info(self, lat: float, lon: float) -> APIWeatherData:
        url = f"{self.base_url}/data/2.5/weather"

        params = {"lat": lat, "lon": lon, "appid": self.api_key, "units": "metric"}

        try:
            async with self.client.get(url, params=params) as response:
                response.raise_for_status()
                data = await response.json()

                result = self.mapper_weather_geo_json(data)
                return result
        except ClientResponseError as e:
            raise WeatherAPIClientException(f"Failed to get city info: {e}") from e
        except TimeoutError as e:
            raise WeatherAPITimeoutException(
                f"Timeout while getting city info: {e}"
            ) from e

    async def get_city_reverse(
        self, lat: float, lon: float
    ) -> tuple[str | None, str | None]:
        url = f"{self.base_url}/geo/1.0/reverse"

        params = {"lat": lat, "lon": lon, "appid": self.api_key}

        try:
            async with self.client.get(url, params=params) as response:
                response.raise_for_status()
                data = await response.json()
                result = self.extract_city_country(data)
                return result
        except ClientResponseError as e:
            raise WeatherAPIClientException(f"Failed to get city reverse: {e}") from e
        except TimeoutError as e:
            raise WeatherAPITimeoutException(
                f"Timeout while getting city reverse: {e}"
            ) from e
