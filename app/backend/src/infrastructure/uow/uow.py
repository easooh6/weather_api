from sqlalchemy.ext.asyncio import AsyncSession
from src.domain.repositories.weather import IWeatherInterface


class SQLAlchemyUnitOfWork:

    def __init__(self, session: AsyncSession, weather: IWeatherInterface):
        self.session = session
        self.weather = weather

    async def commit(self):
        await self.session.commit()

    async def rollback(self):
        await self.session.rollback()
