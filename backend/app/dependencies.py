from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends, HTTPException

from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.config import get_settings, AppSettings
from app.models import User
from app.repositories import UserRepository
from app.services import AuthService
from app.database import get_session
from app.services import CourseService


def get_auth_service(
    db: AsyncSession = Depends(get_session),
    settings: AppSettings = Depends(get_settings),
) -> AuthService:
    return AuthService(db, settings)


def get_course_service(
    db: AsyncSession = Depends(get_session),
) -> CourseService:
    return CourseService(db)


security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    auth_service: AuthService = Depends(get_auth_service),
    db: AsyncSession = Depends(get_session),
) -> User:
    token = credentials.credentials

    user_id = await auth_service.verify_jwt(token)

    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token")

    users_repo = UserRepository(db)
    user = await users_repo.get(user_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user
