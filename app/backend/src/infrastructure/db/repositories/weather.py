from src.domain.repositories import IWeatherInterface
from src.infrastructure.db.models import WeatherData as WeatherModel
from src.domain.entities import WeatherData as WeatherEntity, WeatherUpdateData
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from sqlalchemy.exc import IntegrityError
from src.domain.exceptions import RecordAlreadyExists


class WeatherRepository(IWeatherInterface):

    def __init__(self, session: AsyncSession):
        self.session = session

    @staticmethod
    def mapper_model(model: WeatherModel) -> WeatherEntity:
        return WeatherEntity(
            **{
                "id": model.id,
                "city": model.city,
                "country": model.country,
                "latitude": model.latitude,
                "longitude": model.longitude,
                "temperature": model.temperature,
                "humidity": model.humidity,
                "pressure": model.pressure,
                "created_at": model.created_at,
                "updated_at": model.updated_at,
            }
        )

    async def get(
        self,
        country: str | None,
        city: str | None,
        latitude: float | None,
        longitude: float | None,
    ) -> WeatherEntity | None:

        query = select(WeatherModel)

        if latitude is not None and longitude is not None:
            query = query.where(
                WeatherModel.latitude == latitude, WeatherModel.longitude == longitude
            )

        elif country is not None and city is not None:
            query = query.where(
                WeatherModel.country == country, WeatherModel.city == city
            )
        else:
            return None

        result = (await self.session.execute(query)).scalars().first()

        if result is None:
            return None

        entity = self.mapper_model(result)

        return entity

    async def add(self, data: WeatherEntity) -> WeatherEntity:

        model = WeatherModel(**data.to_dict())

        self.session.add(model)

        try:
            await self.session.flush()
        except IntegrityError as exc:
            raise RecordAlreadyExists(
                f"Weather for {data.city}, {data.country} already exists."
            ) from exc

        return self.mapper_model(model)

    async def update_by_city_country(
        self, data: WeatherUpdateData
    ) -> WeatherEntity | None:
        query = select(WeatherModel).where(
            WeatherModel.city == data.city, WeatherModel.country == data.country
        )
        result = (await self.session.execute(query)).scalar_one_or_none()

        if result is None:
            return None

        for field, value in data.to_dict().items():
            if value is not None:
                setattr(result, field, value)

        await self.session.flush()
        await self.session.refresh(result)

        return self.mapper_model(result)

    async def list_batch(self, limit: int, offset: int = 0) -> list[WeatherEntity]:
        query = (
            select(WeatherModel)
            .order_by(WeatherModel.id.asc())
            .limit(limit)
            .offset(offset)
        )
        rows = (await self.session.execute(query)).scalars().all()
        return [self.mapper_model(row) for row in rows]

    async def delete(self, id: int) -> bool:
        query = delete(WeatherModel).where(WeatherModel.id == id)
        result = await self.session.execute(query)

        await self.session.flush()
        return result.rowcount > 0
