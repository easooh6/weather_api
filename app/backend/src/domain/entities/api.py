from dataclasses import dataclass
from datetime import datetime


@dataclass
class APIWeatherData:
    latitude: float
    longitude: float
    temperature: float
    humidity: float
    pressure: float
