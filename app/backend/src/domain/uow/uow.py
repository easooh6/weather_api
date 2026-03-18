from abc import ABC, abstractmethod
from src.domain.repositories import IWeatherInterface


class IUnitOfWork(ABC):
    weather: IWeatherInterface

    @abstractmethod
    async def commit(self):
        pass

    @abstractmethod
    async def rollback(self):
        pass
