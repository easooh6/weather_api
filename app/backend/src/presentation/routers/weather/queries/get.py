from pydantic_extra_types.coordinate import Latitude, Longitude
from pydantic import BaseModel
from typing import Optional


class WeatherGetQuery(BaseModel):
    lon: Optional[Longitude] = None
    lat: Optional[Latitude] = None
    city: str | None = None
    country: str | None = None
