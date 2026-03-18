from pydantic_settings import BaseSettings
from pathlib import Path


class WeatherAPISettings(BaseSettings):
    WEATHER_URL: str
    WEATHER_API: str

    class Config:
        env_file = str(Path(__file__).resolve().parents[4] / ".env")
        extra = "ignore"
