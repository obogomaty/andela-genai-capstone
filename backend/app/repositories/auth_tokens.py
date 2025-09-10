from typing import Optional

from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.auth_token import AuthToken
from .base import GenericRepository


class AuthTokenRepository(GenericRepository[AuthToken]):
    def __init__(self, session: AsyncSession):
        super().__init__(AuthToken, session)

    async def get_by_token(self, token: str) -> Optional[AuthToken]:
        statement = select(AuthToken).where(AuthToken.token == token)
        result = await self.session.execute(statement)
        return result.scalars().first()

    async def mark_as_used(self, token: AuthToken) -> None:
        token.is_used = True
        await self.session.commit()

    async def delete(self, id: str) -> bool:
        statement = select(AuthToken).where(AuthToken.id == id)
        result = await self.session.execute(statement)
        token = result.scalars().first()
        if token:
            await self.session.delete(token)
            await self.session.commit()
            return True
        return False
