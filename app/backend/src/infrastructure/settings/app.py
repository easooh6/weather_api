from pydantic_settings import BaseSettings
from pathlib import Path


class AppSettings(BaseSettings):
    APP_HOST: str
    APP_PORT: int
    APP_RELOAD: bool
    APP_LOG_LEVEL: str

    class Config:
        env_file = str(Path(__file__).resolve().parents[4] / ".env")
        extra = "ignore"
