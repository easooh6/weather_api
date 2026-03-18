from src.infrastructure.settings.db import DBSettings
from src.infrastructure.settings.weather_api import WeatherAPISettings
from src.infrastructure.settings.app import AppSettings


class Settings:
    def __init__(self):
        self.db = DBSettings()
        self.weather = WeatherAPISettings()
        self.app = AppSettings()


settings = Settings()
