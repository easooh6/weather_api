from pydantic import BaseModel


class WeatherDTO(BaseModel):
    id: int | None = None
    city: str
    country: str
    latitude: float
    longitude: float
    temperature: float
    humidity: float
    pressure: float


class WeatherUpdateDTO(BaseModel):
    city: str
    country: str
    latitude: float | None = None
    longitude: float | None = None
    temperature: float | None = None
    humidity: float | None = None
    pressure: float | None = None
