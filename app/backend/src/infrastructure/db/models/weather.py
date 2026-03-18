from src.infrastructure.db.models.base import Base
from sqlalchemy import (
    String,
    Integer,
    Float,
    DateTime,
    func,
    Index,
    CheckConstraint,
    UniqueConstraint,
)
from datetime import datetime
from sqlalchemy.orm import Mapped, mapped_column


class WeatherData(Base):

    __tablename__ = "weatherdata"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    city: Mapped[str] = mapped_column(String, nullable=False)
    country: Mapped[str] = mapped_column(String, nullable=False)
    latitude: Mapped[float] = mapped_column(
        Float, CheckConstraint("latitude >= -90 AND latitude <= 90"), nullable=False
    )
    longitude: Mapped[float] = mapped_column(
        Float, CheckConstraint("longitude >= -180 AND longitude <= 180"), nullable=False
    )

    temperature: Mapped[float] = mapped_column(Float, nullable=False)
    humidity: Mapped[float] = mapped_column(Float, nullable=False)
    pressure: Mapped[float] = mapped_column(Float, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), index=True, server_default=func.now()
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    __table_args__ = (
        Index("ix_weather_lat_lon", "latitude", "longitude"),
        Index("ix_weather_city_country", "city", "country"),
        UniqueConstraint("city", "country", name="uq_city_country"),
    )
