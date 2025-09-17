from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends, HTTPException

from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.config import get_settings, AppSettings
from app.models import User
from app.repositories import (
    UserRepository,
    AuthTokenRepository,
    CourseRepository,
    DocumentRepository,
    FlashcardRepository,
)
from app.services import AuthService, CourseService, DocumentService, FlashcardService
from app.database import get_session


def get_user_repository(
    db: AsyncSession = Depends(get_session),
) -> UserRepository:
    return UserRepository(db)


def get_auth_token_repository(
    db: AsyncSession = Depends(get_session),
) -> AuthTokenRepository:
    return AuthTokenRepository(db)


def get_course_repository(
    db: AsyncSession = Depends(get_session),
) -> CourseRepository:
    return CourseRepository(db)


def get_document_repository(
    db: AsyncSession = Depends(get_session),
) -> DocumentRepository:
    return DocumentRepository(db)


def get_flashcard_repository(
    db: AsyncSession = Depends(get_session),
) -> FlashcardRepository:
    return FlashcardRepository(db)


def get_auth_service(
    user_repository: UserRepository = Depends(get_user_repository),
    auth_token_repository: AuthTokenRepository = Depends(get_auth_token_repository),
    settings: AppSettings = Depends(get_settings),
) -> AuthService:
    return AuthService(settings, user_repository, auth_token_repository)


def get_course_service(
    settings: AppSettings = Depends(get_settings),
    course_repo: CourseRepository = Depends(get_course_repository),
) -> CourseService:
    return CourseService(settings, course_repo)


def get_document_service(
    course_repository: CourseRepository = Depends(get_course_repository),
    document_repository: DocumentRepository = Depends(get_document_repository),
    settings: AppSettings = Depends(get_settings),
) -> DocumentService:
    return DocumentService(settings, course_repository, document_repository)


def get_flashcard_service(
    settings: AppSettings = Depends(get_settings),
    flashcard_repo: FlashcardRepository = Depends(get_flashcard_repository),
    course_repo: CourseRepository = Depends(get_course_repository),
) -> FlashcardService:
    return FlashcardService(settings, flashcard_repo, course_repo)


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
