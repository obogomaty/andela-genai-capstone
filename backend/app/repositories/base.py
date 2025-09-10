from abc import ABC, abstractmethod
from typing import Generic, TypeVar, Optional, Type, Sequence

from sqlmodel import SQLModel, select
from sqlalchemy.ext.asyncio import AsyncSession

T = TypeVar("T", bound=SQLModel)


class Repository(ABC, Generic[T]):
    @abstractmethod
    async def create(self, record: T) -> T:
        pass

    @abstractmethod
    async def get(self, id: str) -> Optional[T]:
        pass

    @abstractmethod
    async def update(self, id: str, updates: dict) -> Optional[T]:
        pass

    @abstractmethod
    async def delete(self, id: str) -> bool:
        pass

    @abstractmethod
    async def list(self, skip: int = 0, limit: int = 100) -> Sequence[T]:
        pass


class GenericRepository(Repository[T]):
    def __init__(self, model: Type[T], session: AsyncSession):
        self.model = model
        self.session = session

    async def create(self, record: T) -> T:
        self.session.add(record)
        await self.session.commit()
        await self.session.refresh(record)
        return record

    async def get(self, id: str) -> Optional[T]:
        statement = select(self.model).where(self.model.id == id)
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def update(self, id: str, updates: dict) -> Optional[T]:
        record = await self.get(id)
        if record:
            for key, value in updates.items():
                if hasattr(record, key):
                    setattr(record, key, value)
            await self.session.commit()
            await self.session.refresh(record)
            return record
        return None

    async def delete(self, id: str) -> bool:
        record = await self.get(id)
        if record:
            await self.session.delete(record)
            await self.session.commit()
            return True
        return False

    async def list(self, skip: int = 0, limit: int = 100) -> Sequence[T]:
        statement = select(self.model).offset(skip).limit(limit)
        result = await self.session.execute(statement)
        return result.scalars().all()
