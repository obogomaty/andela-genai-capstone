from typing import Annotated, TypeAlias

from langchain_core.language_models.chat_models import BaseChatModel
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
    LearningActivityRepository,
    LearningStateRepository,
    LearningReviewRepository,
    AITokenTrackerRepository,
    ChatThreadRepository,
)
from app.services import (
    AuthService,
    CourseService,
    DocumentService,
    HealthService,
    UserService,
    KeyValStoreService,
    LearningActivityService,
    ChatThreadService,
    SubscriptionService,
)
from app.services.adaptive_schedulers import create_scheduler
from app.services.ai.chat.service import ChatService

from app.services.ai.generators import (
    FlashcardGenerator,
    MCQGenerator,
    FillInTheBlankQuestionGenerator,
    TrueFalseQuestionGenerator,
)
from app.services.ai.common import (
    get_llm as create_chat_model,
    get_vector_store as create_vector_store,
)
from app.services.ai import PromptInjectionFirewall
from app.services.cache import CacheService, create_cache_service
from app.services.moderation import ContentModerationService
from app.database import get_session

from langchain_core.vectorstores import VectorStore
from langchain_core.stores import BaseStore

AppSettingsDep = Annotated[AppSettings, Depends(get_settings)]


def get_kv_store(settings: AppSettingsDep) -> BaseStore[str, bytes]:
    return KeyValStoreService(settings).get_store()


def get_vector_store(settings: AppSettingsDep) -> VectorStore:
    return create_vector_store(settings)


def get_cache_provider(settings: Annotated[AppSettings, Depends(get_settings)]) -> CacheService:
    return create_cache_service(settings)


CacheProviderDep: TypeAlias = Annotated[CacheService, Depends(get_cache_provider)]


def get_user_repository(
    db: Annotated[AsyncSession, Depends(get_session)],
) -> UserRepository:
    return UserRepository(db)


def get_auth_token_repository(
    db: Annotated[AsyncSession, Depends(get_session)],
) -> AuthTokenRepository:
    return AuthTokenRepository(db)


def get_course_repository(
    db: Annotated[AsyncSession, Depends(get_session)],
) -> CourseRepository:
    return CourseRepository(db)


def get_document_repository(
    db: Annotated[AsyncSession, Depends(get_session)],
) -> DocumentRepository:
    return DocumentRepository(db)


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


def get_user_service(
    settings: Annotated[AppSettings, Depends(get_settings)],
    user_repository: Annotated[UserRepository, Depends(get_user_repository)],
    cache_provider: Annotated[CacheService, Depends(get_cache_provider)],
) -> UserService:
    return UserService(settings, user_repository, cache_provider)


def get_ai_token_tracker_repository(
    db: Annotated[AsyncSession, Depends(get_session)],
) -> AITokenTrackerRepository:
    return AITokenTrackerRepository(db)


AITokenTrackerRepositoryDep: TypeAlias = Annotated[
    AITokenTrackerRepository, Depends(get_ai_token_tracker_repository)
]


def get_auth_service(
    settings: Annotated[AppSettings, Depends(get_settings)],
    user_repository: Annotated[UserRepository, Depends(get_user_repository)],
    auth_token_repository: Annotated[AuthTokenRepository, Depends(get_auth_token_repository)],
) -> AuthService:
    return AuthService(settings, user_repository, auth_token_repository)


def get_course_service(
    settings: Annotated[AppSettings, Depends(get_settings)],
    course_repo: Annotated[CourseRepository, Depends(get_course_repository)],
) -> CourseService:
    return CourseService(settings, course_repo)


def get_document_service(
    course_repository: Annotated[CourseRepository, Depends(get_course_repository)],
    document_repository: Annotated[DocumentRepository, Depends(get_document_repository)],
    settings: Annotated[AppSettings, Depends(get_settings)],
    kv_store: Annotated[BaseStore[str, bytes], Depends(get_kv_store)],
    vector_store: Annotated[VectorStore, Depends(get_vector_store)],
) -> DocumentService:
    return DocumentService(
        settings=settings,
        course_repo=course_repository,
        document_repo=document_repository,
        doc_store=kv_store,
        vector_store=vector_store,
    )


def get_learning_activity_service(
    settings: Annotated[AppSettings, Depends(get_settings)],
    learning_activity_repo: Annotated[
        LearningActivityRepository, Depends(get_learning_activity_repository)
    ],
    course_repo: Annotated[CourseRepository, Depends(get_course_repository)],
    state_repo: Annotated[LearningStateRepository, Depends(get_learning_state_repository)],
    review_repo: Annotated[LearningReviewRepository, Depends(get_learning_review_repository)],
) -> LearningActivityService:
    return LearningActivityService(
        settings=settings,
        activity_repo=learning_activity_repo,
        course_repo=course_repo,
        state_repo=state_repo,
        review_repo=review_repo,
        scheduler=create_scheduler(),
    )


LearningActivityRepoDep: TypeAlias = Annotated[
    LearningActivityRepository, Depends(get_learning_activity_repository)
]
LearningActivityServiceDep: TypeAlias = Annotated[
    LearningActivityService, Depends(get_learning_activity_service)
]


def get_subscription_service(
    settings: Annotated[AppSettings, Depends(get_settings)],
    cache: CacheProviderDep,
    token_tracker_repo: AITokenTrackerRepositoryDep,
) -> SubscriptionService:
    return SubscriptionService(
        settings=settings,
        cache=cache,
        token_tracker_repo=token_tracker_repo,
    )


SubscriptionServiceDep: TypeAlias = Annotated[
    SubscriptionService, Depends(get_subscription_service)
]


def get_health_service(
    settings: Annotated[AppSettings, Depends(get_settings)],
    db: Annotated[AsyncSession, Depends(get_session)],
) -> HealthService:
    return HealthService(settings=settings, db=db)


def get_chat_model(
    settings: Annotated[AppSettings, Depends(get_settings)],
) -> BaseChatModel:
    return create_chat_model(settings)


def get_prompt_injection_firewall(
    settings: Annotated[AppSettings, Depends(get_settings)],
) -> PromptInjectionFirewall:
    return PromptInjectionFirewall(settings)


def get_moderation_service(settings: AppSettingsDep) -> ContentModerationService:
    return ContentModerationService(settings)


ModerationServiceDep: TypeAlias = Annotated[
    ContentModerationService, Depends(get_moderation_service)
]


def get_chat_service(
    settings: Annotated[AppSettings, Depends(get_settings)],
    course_repo: Annotated[CourseRepository, Depends(get_course_repository)],
    document_repo: Annotated[DocumentRepository, Depends(get_document_repository)],
    chat_thread_repo: Annotated[ChatThreadRepository, Depends(get_chat_thread_repository)],
    learning_activity_repo: LearningActivityRepoDep,
    document_service: Annotated[DocumentService, Depends(get_document_service)],
    subscription_service: Annotated[SubscriptionService, Depends(get_subscription_service)],
    moderation_service: ModerationServiceDep,
    chat_model: Annotated[BaseChatModel, Depends(get_chat_model)],
    token_tracker_repo: Annotated[
        AITokenTrackerRepository, Depends(get_ai_token_tracker_repository)
    ],
    prompt_injection_firewall: Annotated[
        PromptInjectionFirewall, Depends(get_prompt_injection_firewall)
    ],
    kv_store: Annotated[BaseStore[str, bytes], Depends(get_kv_store)],
) -> ChatService:
    return ChatService(
        settings=settings,
        chat_model=chat_model,
        course_repo=course_repo,
        document_repo=document_repo,
        chat_thread_repo=chat_thread_repo,
        learning_activity_repo=learning_activity_repo,
        document_service=document_service,
        subscription_service=subscription_service,
        moderation_service=moderation_service,
        token_tracker_repo=token_tracker_repo,
        prompt_injection_firewall=prompt_injection_firewall,
        kv_store=kv_store,
    )


def get_chat_thread_service(
    settings: Annotated[AppSettings, Depends(get_settings)],
    chat_thread_repo: Annotated[ChatThreadRepository, Depends(get_chat_thread_repository)],
) -> ChatThreadService:
    return ChatThreadService(
        settings=settings,
        chat_thread_repo=chat_thread_repo,
    )


def get_flashcard_generator(
    settings: Annotated[AppSettings, Depends(get_settings)],
    course_repo: Annotated[CourseRepository, Depends(get_course_repository)],
    chat_model: Annotated[BaseChatModel, Depends(get_chat_model)],
    document_service: Annotated[DocumentService, Depends(get_document_service)],
    subscription_service: SubscriptionServiceDep,
    token_tracker_repo: Annotated[
        AITokenTrackerRepository, Depends(get_ai_token_tracker_repository)
    ],
) -> FlashcardGenerator:
    return FlashcardGenerator(
        settings=settings,
        chat_model=chat_model,
        course_repo=course_repo,
        document_service=document_service,
        subscription_service=subscription_service,
        token_tracker_repo=token_tracker_repo,
    )


def get_mcq_generator(
    settings: Annotated[AppSettings, Depends(get_settings)],
    course_repo: Annotated[CourseRepository, Depends(get_course_repository)],
    chat_model: Annotated[BaseChatModel, Depends(get_chat_model)],
    document_service: Annotated[DocumentService, Depends(get_document_service)],
    subscription_service: SubscriptionServiceDep,
    token_tracker_repo: Annotated[
        AITokenTrackerRepository, Depends(get_ai_token_tracker_repository)
    ],
) -> MCQGenerator:
    return MCQGenerator(
        settings=settings,
        chat_model=chat_model,
        course_repo=course_repo,
        document_service=document_service,
        subscription_service=subscription_service,
        token_tracker_repo=token_tracker_repo,
    )


def get_fill_in_the_blank_generator(
    settings: Annotated[AppSettings, Depends(get_settings)],
    course_repo: Annotated[CourseRepository, Depends(get_course_repository)],
    chat_model: Annotated[BaseChatModel, Depends(get_chat_model)],
    document_service: Annotated[DocumentService, Depends(get_document_service)],
    subscription_service: SubscriptionServiceDep,
    token_tracker_repo: Annotated[
        AITokenTrackerRepository, Depends(get_ai_token_tracker_repository)
    ],
) -> FillInTheBlankQuestionGenerator:
    return FillInTheBlankQuestionGenerator(
        settings=settings,
        chat_model=chat_model,
        course_repo=course_repo,
        document_service=document_service,
        subscription_service=subscription_service,
        token_tracker_repo=token_tracker_repo,
    )


def get_true_false_generator(
    settings: Annotated[AppSettings, Depends(get_settings)],
    course_repo: Annotated[CourseRepository, Depends(get_course_repository)],
    chat_model: Annotated[BaseChatModel, Depends(get_chat_model)],
    document_service: Annotated[DocumentService, Depends(get_document_service)],
    subscription_service: SubscriptionServiceDep,
    token_tracker_repo: Annotated[
        AITokenTrackerRepository, Depends(get_ai_token_tracker_repository)
    ],
) -> TrueFalseQuestionGenerator:
    return TrueFalseQuestionGenerator(
        settings=settings,
        chat_model=chat_model,
        course_repo=course_repo,
        document_service=document_service,
        subscription_service=subscription_service,
        token_tracker_repo=token_tracker_repo,
    )


security = HTTPBearer()


async def get_current_user(
    settings: AppSettingsDep,
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)],
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
    user_service: Annotated[UserService, Depends(get_user_service)],
) -> User:
    token = credentials.credentials

    user_id = await AuthService.verify_jwt(settings, token)

    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token")

    user = await user_service.get_user(user_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user


FlashcardGeneratorDep: TypeAlias = Annotated[FlashcardGenerator, Depends(get_flashcard_generator)]
MCQGeneratorDep: TypeAlias = Annotated[MCQGenerator, Depends(get_mcq_generator)]
FillInTheBlankQuestionGeneratorDep: TypeAlias = Annotated[
    FillInTheBlankQuestionGenerator, Depends(get_fill_in_the_blank_generator)
]
TrueFalseQuestionGeneratorDep: TypeAlias = Annotated[
    TrueFalseQuestionGenerator, Depends(get_true_false_generator)
]

CurrentUserDep: TypeAlias = Annotated[User, Depends(get_current_user)]
