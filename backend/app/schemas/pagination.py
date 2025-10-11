from collections.abc import Sequence
from typing import Annotated, Generic, TypeAlias, TypeVar

from fastapi import Query, Depends
from pydantic import BaseModel, Field, computed_field


class PaginationParams(BaseModel):
    page: int = Field(1, ge=1)
    size: int = Field(20, ge=1, le=100)
    order_by: list[tuple[str, str]] = Field(default=[("created_at", "desc")])
    next_cursor: Annotated[
        str | None, Field(default=None, description="The cursor for the next page")
    ] = None
    previous_cursor: Annotated[
        str | None, Field(default=None, description="The cursor for the previous page")
    ] = None

    @computed_field
    @property
    def offset(self) -> int:
        return (self.page - 1) * self.size

    def compute_pages(self, total: int) -> int:
        return (total + self.size - 1) // self.size if self.size > 0 else 0

    @computed_field
    @property
    def cursor_direction(self) -> str | None:
        return (
            "asc"
            if self.next_cursor is not None
            else ("desc" if self.previous_cursor is not None else None)
        )


def _parse_order_by(order_by_str: str) -> list[tuple[str, str]]:
    """
    Parse order_by string like "created_at:desc,name:asc"
    Returns: [("created_at", "desc"), ("name", "asc")]
    """
    if not order_by_str:
        return []

    clauses = []
    for clause in order_by_str.split(","):
        parts = clause.strip().split(":")
        if len(parts) == 1:
            field, direction = parts[0], "asc"
        elif len(parts) == 2:
            field, direction = parts[0], parts[1]
        else:
            continue

        if field and direction in ["asc", "desc"]:
            clauses.append((field, direction))

    return clauses


T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    items: Sequence[T]
    total: int
    page: int
    size: int
    pages: int


class CursorPaginatedResponse(BaseModel, Generic[T]):
    items: Sequence[T]
    next_cursor: str | None = None
    has_more: bool
    total: int


async def pagination_params_dependency(
    page: Annotated[int, Query(ge=1)] = 1,
    size: Annotated[int, Query(ge=1, le=100)] = 20,
    order_by: Annotated[
        str | None, Query(description="Comma-separated: field1:desc,field2:asc")
    ] = None,
) -> PaginationParams:
    if order_by:
        order_clauses = _parse_order_by(order_by)
        return PaginationParams(page=page, size=size, order_by=order_clauses)

    return PaginationParams(page=page, size=size)


PaginationParamsDep: TypeAlias = Annotated[PaginationParams, Depends(pagination_params_dependency)]
