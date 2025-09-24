from typing import Optional
from sqlmodel import select
from sqlalchemy.ext.asyncio.session import AsyncSession

from app.models import User
from .base import GenericRepository


class UserRepository(GenericRepository[User]):
    def __init__(self, session: AsyncSession):
        super().__init__(User, session)

    async def get_by_email(self, email: str) -> Optional[User]:
        statement = select(User).where(User.email == email)

        result = await self.session.execute(statement)
        return result.scalars().first()
