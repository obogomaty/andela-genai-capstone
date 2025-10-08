from collections.abc import Sequence

from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Document
from .base import GenericRepository


class DocumentRepository(GenericRepository[Document]):
    def __init__(self, session: AsyncSession):
        super().__init__(Document, session)

    async def get_by_course_id(
        self, course_id: str, skip: int = 0, limit: int = 100
    ) -> list[Document]:
        statement = (
            select(Document)
            .where(Document.course_id == course_id)
            .order_by(Document.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(statement)
        return result.scalars().all()

    async def get_by_course_id_and_file_hash(
        self, course_id: str, file_hash: str
    ) -> Document | None:
        statement = (
            select(Document)
            .where(Document.course_id == course_id)
            .where(Document.file_hash == file_hash)
        )
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def get_by_course_id_and_filename(self, course_id: str, filename: str) -> Document | None:
        statement = (
            select(Document)
            .where(Document.course_id == course_id)
            .where(Document.filename == filename)
        )
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def get_by_ids_for_course(self, course_id: str, ids: list[str]) -> Sequence[Document]:
        statement = (
            select(Document).where(Document.course_id == course_id).where(Document.id.in_(ids))
        )
        result = await self.session.execute(statement)
        return result.scalars().all()

    async def get_by_owner(self, user_id: str, id: str) -> Document | None:
        statement = select(Document).where(Document.user_id == user_id).where(Document.id == id)
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()
