from abc import ABC, abstractmethod
from typing import Any, Generic, TypeVar, override
from collections.abc import Sequence

from sqlmodel import SQLModel, select
from sqlalchemy.ext.asyncio import AsyncSession

T = TypeVar("T", bound=SQLModel)


class Repository(ABC, Generic[T]):
    @abstractmethod
    async def create(self, record: T) -> T: ...

    @abstractmethod
    async def get(self, id: str) -> T | None: ...

    @abstractmethod
    async def update(self, id: str, updates: dict[str, Any]) -> T | None: ...

    @abstractmethod
    async def delete(self, id: str) -> bool: ...

    @abstractmethod
    async def get_list(self, skip: int = 0, limit: int = 100) -> Sequence[T]: ...

    @abstractmethod
    async def get_by_ids(self, ids: list[str]) -> Sequence[T]: ...


class GenericRepository(Repository[T]):
    def __init__(self, model: type[T], session: AsyncSession):
        self.model = model
        self.session = session

    @override
    async def create(self, record: T) -> T:
        self.session.add(record)
        await self.session.commit()
        await self.session.refresh(record)
        return record

    @override
    async def get(self, id: str) -> T | None:
        statement = select(self.model).where(self.model.id == id)
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    @override
    async def update(self, id: str, updates: dict[str, Any]) -> T | None:
        record = await self.get(id)
        if record:
            for key, value in updates.items():
                if hasattr(record, key):
                    setattr(record, key, value)
            await self.session.commit()
            await self.session.refresh(record)
            return record
        return None

    @override
    async def delete(self, id: str) -> bool:
        record = await self.get(id)
        if record:
            await self.session.delete(record)
            await self.session.commit()
            return True
        return False

    @override
    async def get_list(self, skip: int = 0, limit: int = 100) -> Sequence[T]:
        statement = select(self.model).offset(skip).limit(limit)
        result = await self.session.execute(statement)
        return result.scalars().all()

    @override
    async def get_by_ids(self, ids: list[str]) -> Sequence[T]:
        statement = select(self.model).where(self.model.id.in_(ids))
        result = await self.session.execute(statement)
        return result.scalars().all()
