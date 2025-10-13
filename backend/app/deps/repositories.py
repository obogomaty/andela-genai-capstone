from typing import Annotated, TypeAlias

from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends

from app.config import get_settings, AppSettings
from app.repositories import (
    UserRepository,
    AuthTokenRepository,
    CourseRepository,
    DocumentRepository,
    LearningActivityRepository,
    LearningStateRepository,
    LearningReviewRepository,
    AITokenTrackerRepository,
    ChatThreadRepository,
)


from app.services.cache import CacheService, create_cache_service
from app.database import get_session

AppSettingsDep = Annotated[AppSettings, Depends(get_settings)]


def get_cache_provider(settings: Annotated[AppSettings, Depends(get_settings)]) -> CacheService:
    return create_cache_service(settings)


CacheProviderDep: TypeAlias = Annotated[CacheService, Depends(get_cache_provider)]


def get_user_repository(
    db: Annotated[AsyncSession, Depends(get_session)],
) -> UserRepository:
    return UserRepository(db)


UserRepositoryDep: TypeAlias = Annotated[UserRepository, Depends(get_user_repository)]


def get_auth_token_repository(
    db: Annotated[AsyncSession, Depends(get_session)],
) -> AuthTokenRepository:
    return AuthTokenRepository(db)


AuthTokenRepositoryDep: TypeAlias = Annotated[
    AuthTokenRepository, Depends(get_auth_token_repository)
]


def get_course_repository(
    db: Annotated[AsyncSession, Depends(get_session)],
) -> CourseRepository:
    return CourseRepository(db)


CourseRepositoryDep: TypeAlias = Annotated[CourseRepository, Depends(get_course_repository)]


def get_document_repository(
    db: Annotated[AsyncSession, Depends(get_session)],
) -> DocumentRepository:
    return DocumentRepository(db)


DocumentRepositoryDep: TypeAlias = Annotated[DocumentRepository, Depends(get_document_repository)]


def get_learning_activity_repository(
    db: Annotated[AsyncSession, Depends(get_session)],
) -> LearningActivityRepository:
    return LearningActivityRepository(db)


def get_learning_state_repository(
    db: Annotated[AsyncSession, Depends(get_session)],
) -> LearningStateRepository:
    return LearningStateRepository(db)


def get_learning_review_repository(
    db: Annotated[AsyncSession, Depends(get_session)],
) -> LearningReviewRepository:
    return LearningReviewRepository(db)


def get_chat_thread_repository(
    db: Annotated[AsyncSession, Depends(get_session)],
) -> ChatThreadRepository:
    return ChatThreadRepository(db)


def get_ai_token_tracker_repository(
    db: Annotated[AsyncSession, Depends(get_session)],
) -> AITokenTrackerRepository:
    return AITokenTrackerRepository(db)


TokenTrackerRepositoryDep: TypeAlias = Annotated[
    AITokenTrackerRepository, Depends(get_ai_token_tracker_repository)
]

LearningActivityRepositoryDep: TypeAlias = Annotated[
    LearningActivityRepository, Depends(get_learning_activity_repository)
]
LearningStateRepositoryDep: TypeAlias = Annotated[
    LearningStateRepository, Depends(get_learning_state_repository)
]
LearningReviewRepositoryDep: TypeAlias = Annotated[
    LearningReviewRepository, Depends(get_learning_review_repository)
]
ChatThreadRepositoryDep: TypeAlias = Annotated[
    ChatThreadRepository, Depends(get_chat_thread_repository)
]
