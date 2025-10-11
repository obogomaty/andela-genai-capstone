from abc import ABC, abstractmethod
import base64
import json
from typing import Any, Generic, TypeVar, override
from collections.abc import Sequence
from enum import StrEnum

from sqlmodel import SQLModel, select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel.sql.expression import SelectOfScalar
from pydantic import BaseModel
from loguru import logger

T = TypeVar("T", bound=SQLModel)


class FilterOperator(StrEnum):
    EQ = "eq"
    NE = "ne"
    GT = "gt"
    GTE = "gte"
    LT = "lt"
    LTE = "lte"
    IN = "in"
    LIKE = "like"


class FilterCondition(BaseModel):
    field: str
    operator: FilterOperator = FilterOperator.EQ
    value: str | int | float | bool | list[str | int | float | bool]


ALLOWED_FILTER_COLUMNS = {
    "Course": {"user_id", "status", "name"},
    "Document": {"user_id", "course_id", "status"},
    "Flashcard": {"user_id", "course_id", "status"},
}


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

    def _sanitize_filters(
        self, filters: list[FilterCondition] | None = None
    ) -> list[FilterCondition]:
        if not filters:
            return []
        return [filter for filter in filters if hasattr(self.model, filter.field)]

    def _apply_filters(
        self,
        query: SelectOfScalar[T],
        filters: list[FilterCondition] | None = None,
    ) -> SelectOfScalar[T]:
        if not filters:
            return query

        safe_filters = self._sanitize_filters(filters)

        for filter in safe_filters:
            if not hasattr(self.model, filter.field):
                continue
            column = getattr(self.model, filter.field)

            if filter.operator == FilterOperator.EQ:
                query = query.where(column == filter.value)
            elif filter.operator == FilterOperator.NE:
                query = query.where(column != filter.value)
            elif filter.operator == FilterOperator.GT:
                query = query.where(column > filter.value)
            elif filter.operator == FilterOperator.GTE:
                query = query.where(column >= filter.value)
            elif filter.operator == FilterOperator.LT:
                query = query.where(column < filter.value)
            elif filter.operator == FilterOperator.LTE:
                query = query.where(column <= filter.value)
            elif filter.operator == FilterOperator.IN:
                query = query.where(column.in_(filter.value))
            elif filter.operator == FilterOperator.LIKE:
                query = query.where(column.like(filter.value))

        return query

    def _apply_order_by(
        self,
        query: SelectOfScalar[T],
        order_by: list[tuple[str, str]] | None = None,
    ) -> SelectOfScalar[T]:
        if not order_by:
            return query
        order_clauses = []
        for field, direction in order_by:
            if hasattr(self.model, field):
                column = getattr(self.model, field)
                if direction.lower() == "desc":
                    order_clauses.append(column.desc())
                else:
                    order_clauses.append(column.asc())
        if order_clauses:
            query = query.order_by(*order_clauses)
        return query

    async def get_list_with_count(
        self,
        offset: int = 0,
        limit: int = 20,
        filters: list[FilterCondition] | None = None,
        order_by: list[tuple[str, str]] | None = None,
    ) -> tuple[Sequence[T], int]:
        limit = min(max(limit, 1), 100)

        query = select(self.model)

        query = self._apply_filters(query, filters)
        query = self._apply_order_by(query, order_by)

        count_query = select(func.count()).select_from(query.subquery())
        total_count = (await self.session.execute(count_query)).scalar() or 0

        paginated_query = query.offset(offset).limit(limit)
        items = (await self.session.execute(paginated_query)).scalars().all()

        return items, total_count

    async def get_list_cursor(
        self,
        limit: int = 20,
        filters: list[FilterCondition] | None = None,
        cursor: str | None = None,  # Base64 encoded ID or timestamp
        order_by: str = "created_at",
        order_direction: str = "asc",
        tiebreaker_field: str = "id",
    ) -> tuple[Sequence[T], str | None, int]:
        """
        Returns (items, next_cursor).
        """
        limit = min(max(limit, 1), 100)

        query = select(self.model)
        query = self._apply_filters(query, filters)

        count_query = select(func.count()).select_from(query.subquery())
        total_count = (await self.session.execute(count_query)).scalar() or 0

        # Apply ordering (primary + tiebreaker)
        primary_col = getattr(self.model, order_by)
        tiebreaker_col = getattr(self.model, tiebreaker_field)

        if order_direction == "desc":
            query = query.order_by(primary_col.desc(), tiebreaker_col.desc())
        else:
            query = query.order_by(primary_col.asc(), tiebreaker_col.asc())

        if cursor:
            try:
                cursor_data = self._decode_cursor(cursor)
                query = self._apply_cursor_condition(
                    query, cursor_data, primary_col, tiebreaker_col, order_direction
                )
            except Exception as e:
                logger.error(f"Invalid cursor: {e}")
                pass  # Invalid cursor, start from beginning

        query = query.limit(limit + 1)
        items = (await self.session.execute(query)).scalars().all()

        next_cursor = None
        if len(items) > limit:
            items = items[:-1]
            last_item = items[-1]
            next_cursor = self._encode_cursor(
                getattr(last_item, order_by), getattr(last_item, tiebreaker_field)
            )

        return items, next_cursor, total_count

    def _encode_cursor(self, primary_val: Any, tiebreaker_val: Any) -> str:
        """Encode cursor values to base64 string."""
        cursor_data = {"p": str(primary_val), "t": str(tiebreaker_val)}
        return base64.b64encode(json.dumps(cursor_data).encode()).decode()

    def _decode_cursor(self, cursor: str) -> dict[str, str]:
        """Decode cursor string to values."""
        decoded = base64.b64decode(cursor).decode()
        return json.loads(decoded)

    def _apply_cursor_condition(
        self,
        query: SelectOfScalar[T],
        cursor_data: dict[str, str],
        primary_col,
        tiebreaker_col,
        order_direction: str,
    ):
        """Apply cursor condition to query."""
        primary_val = cursor_data["p"]
        tiebreaker_val = cursor_data["t"]

        logger.debug(
            "Type of primary_val: %s, tiebreaker_val: %s", type(primary_val), type(tiebreaker_val)
        )
        # Convert to appropriate types (simplified - handle your specific types)
        try:
            if isinstance(primary_col.type.python_type, (int, float)):
                primary_val = primary_col.type.python_type(primary_val)
            if isinstance(tiebreaker_col.type.python_type, (int, float)):
                tiebreaker_val = tiebreaker_col.type.python_type(tiebreaker_val)
        except (ValueError, TypeError):
            # Keep as string if conversion fails
            pass

        if order_direction == "desc":
            return query.where(
                (primary_col < primary_val)
                | ((primary_col == primary_val) & (tiebreaker_col < tiebreaker_val))
            )
        else:
            return query.where(
                (primary_col > primary_val)
                | ((primary_col == primary_val) & (tiebreaker_col > tiebreaker_val))
            )

    @override
    async def get_by_ids(self, ids: list[str]) -> Sequence[T]:
        statement = select(self.model).where(self.model.id.in_(ids))
        result = await self.session.execute(statement)
        return result.scalars().all()
