from dataclasses import dataclass
from datetime import datetime


@dataclass
class WeatherData:
    city: str
    country: str
    latitude: float
    longitude: float
    temperature: float
    humidity: float
    pressure: float
    id: int | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    def to_dict(self) -> dict:
        return {
            "city": self.city,
            "country": self.country,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "temperature": self.temperature,
            "humidity": self.humidity,
            "pressure": self.pressure,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }


@dataclass
class WeatherUpdateData:
    city: str
    country: str
    latitude: float | None = None
    longitude: float | None = None
    temperature: float | None = None
    humidity: float | None = None
    pressure: float | None = None

    def to_dict(self) -> dict:
        return {
            "city": self.city,
            "country": self.country,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "temperature": self.temperature,
            "humidity": self.humidity,
            "pressure": self.pressure,
        }
