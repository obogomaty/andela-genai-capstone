import secrets
import jwt
from datetime import datetime, timezone, timedelta
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import BackgroundTasks

from app.models import User, AuthToken
from app.repositories import UserRepository, AuthTokenRepository
from app.services.email import messages
from app.config import AppSettings


class AuthService:
    def __init__(self, session: AsyncSession, settings: AppSettings):
        self.session = session
        self.settings = settings
        self.users_repo = UserRepository(session)
        self.tokens_repo = AuthTokenRepository(session)

    async def request_login(
        self, email: str, base_url: str, background_tasks: BackgroundTasks
    ) -> str:
        user = await self.users_repo.get_by_email(email)
        if not user:
            user = await self.users_repo.create(User(email=email))

        # Generate secure token
        token = secrets.token_urlsafe(32)
        expires_at = datetime.now(timezone.utc) + timedelta(
            seconds=self.settings.LOGIN_TOKEN_EXPIRY_SECONDS
        )

        auth_token = AuthToken(user_id=str(user.id), token=token, expires_at=expires_at)
        await self.tokens_repo.create(auth_token)

        background_tasks.add_task(messages.send_login_magic_link, email, token, base_url)
        return token

    async def verify_token(self, token: str) -> Optional[str]:
        auth_token = await self.tokens_repo.get_by_token(token)

        if not auth_token or auth_token.is_used or auth_token.is_expired:
            return None

        await self.tokens_repo.mark_as_used(auth_token)

        now = datetime.now(timezone.utc)
        exp = now + timedelta(seconds=self.settings.ACCESS_TOKEN_EXPIRY_SECONDS)

        payload = {
            "sub": auth_token.user_id,
            "user_id": auth_token.user_id,
            "iat": int(now.timestamp()),
            "exp": int(exp.timestamp()),
        }

        jwt_token = jwt.encode(
            payload, self.settings.JWT_SECRET_KEY, algorithm=self.settings.JWT_ALGORITHM
        )

        return jwt_token

    async def verify_jwt(self, jwt_token: str) -> Optional[str]:
        try:
            payload = jwt.decode(
                jwt_token, self.settings.JWT_SECRET_KEY, algorithms=[self.settings.JWT_ALGORITHM]
            )
            return payload.get("sub")
        except jwt.InvalidTokenError:
            return None
