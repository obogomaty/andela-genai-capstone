import secrets
import jwt
from datetime import datetime, timezone, timedelta
from fastapi import BackgroundTasks

from app.models import User, AuthToken
from app.repositories import UserRepository, AuthTokenRepository
from app.services.email import messages
from app.config import AppSettings


class AuthService:
    def __init__(
        self,
        settings: AppSettings,
        user_repo: UserRepository,
        auth_tokens_repo: AuthTokenRepository,
    ):
        self.settings = settings
        self.users_repo = user_repo
        self.tokens_repo = auth_tokens_repo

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

        background_tasks.add_task(
            messages.send_login_magic_link, self.settings, email, token, base_url
        )
        return token

    async def verify_token(self, token: str) -> str | None:
        auth_token = await self.tokens_repo.get_by_token(token)

        if not auth_token or auth_token.is_used or auth_token.is_expired:
            return None

        await self.tokens_repo.mark_as_used(auth_token)

        now = datetime.now(timezone.utc)
        exp = now + timedelta(seconds=self.settings.ACCESS_TOKEN_EXPIRY_SECONDS)

        user = await self.users_repo.get(auth_token.user_id)
        if user is not None:
            user.login()
            await self.users_repo.update(
                user.id, user.model_dump(include={"last_login", "login_count"})
            )

        payload = {
            "sub": auth_token.user_id,
            "user_id": auth_token.user_id,
            "iat": int(now.timestamp()),
            "exp": int(exp.timestamp()),
        }

        jwt_token = jwt.encode(
            payload,
            self.settings.JWT_SECRET_KEY.get_secret_value(),
            algorithm=self.settings.JWT_ALGORITHM,
        )

        return jwt_token

    @staticmethod
    async def verify_jwt(settings: AppSettings, jwt_token: str) -> str | None:
        try:
            payload = jwt.decode(
                jwt_token,
                settings.JWT_SECRET_KEY.get_secret_value(),
                algorithms=[settings.JWT_ALGORITHM],
            )
            return payload.get("sub")
        except jwt.InvalidTokenError:
            return None
