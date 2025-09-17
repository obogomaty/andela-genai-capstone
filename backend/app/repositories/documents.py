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
