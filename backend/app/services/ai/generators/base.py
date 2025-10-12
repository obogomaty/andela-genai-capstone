from abc import ABC, abstractmethod
from typing import Generic, TypeVar, Any
from time import time

from langchain_core.language_models import BaseChatModel
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import Runnable
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_core.documents import Document as LangchainDocument
from fastapi import BackgroundTasks
from loguru import logger

from app.config import AppSettings
from app.models import LearningActivity as LearningActivityModel
from app.repositories import CourseRepository, AITokenTrackerRepository, LearningActivityRepository
from app.services import DocumentService, SubscriptionService
from app.services.ai.utils import TokenUsageCallback, TokenUsageTrackerMixin
from app.database import async_session
from app.enums import LearningActivityType

from app.schemas.learning import GenerationInput, LearningActivity
from app.telemetry.metrics import record_ai_request
from app.telemetry.tracing import trace_ai_operation, add_llm_span_attributes

T = TypeVar("T", bound=LearningActivity)


class BaseGenerator(Generic[T], TokenUsageTrackerMixin, ABC):
    """
    Abstract base class for all learning activity generators.
    """

    def __init__(
        self,
        *,
        settings: AppSettings,
        chat_model: BaseChatModel,
        course_repo: CourseRepository,
        document_service: DocumentService,
        subscription_service: SubscriptionService,
        token_tracker_repo: AITokenTrackerRepository,
    ):
        self.settings = settings
        self.course_repo = course_repo
        self.token_tracker_repo = token_tracker_repo
        self.document_service = document_service
        self.subscription_service = subscription_service
        self.llm = chat_model

    @abstractmethod
    def get_system_prompt(self, format_instructions: str, num_items: int) -> str: ...

    @abstractmethod
    def get_pydantic_model(self) -> type[T]:
        """Get the Pydantic model for output parsing."""
        ...

    @abstractmethod
    def get_activity_type(self) -> LearningActivityType:
        """Get the learning activity type for database storage."""
        ...

    @abstractmethod
    def get_session_name(self) -> str:
        """Get the session name for token tracking."""
        ...

    @abstractmethod
    def extract_items_for_saving(self, output: T) -> list[Any]: ...

    @abstractmethod
    def get_empty_response(self) -> T:
        """Get empty response when no context is available."""
        ...

    async def generate(
        self,
        input: GenerationInput,
        background_tasks: BackgroundTasks,
    ) -> T:
        logger.info(
            f"Generating {self.get_session_name()} for course {input.course_id} for user {input.user_id}"
        )
        _ = await self.subscription_service.validate_tokens_quota(input.user)
        _ = await self._validate_course_access(input.course_id, input.user_id)

        model_name = self._extract_model_name()

        context = await self._get_context(input)
        if not context:
            logger.info(f"Empty context so {self.get_session_name()} cannot be generated")
            return self.get_empty_response()

        response = await self._execute_generation_with_telemetry(context, input, model_name)

        self._schedule_background_tasks(background_tasks, input, model_name, response)

        return response

    async def _validate_course_access(self, course_id: str, user_id: str):
        course = await self.course_repo.get_by_id_and_user(course_id, user_id)
        if not course:
            raise ValueError("Course not found")
        return course

    def _extract_model_name(self) -> str:
        return getattr(self.llm, "model", getattr(self.llm, "model_name", "unknown"))

    async def _get_context(self, input: GenerationInput) -> str:
        contents: list[LangchainDocument] = await self.document_service.get_documents_contents(
            input.course_id, input.document_ids
        )
        if not contents:
            return ""
        return "\n\n".join(
            [
                f"Content:\n{content.page_content}\nSource: {content.metadata.get('source', '')}"
                for content in contents
                if content
            ]
        )

    async def _execute_generation_with_telemetry(
        self, context: str, input: GenerationInput, model_name: str
    ) -> T:
        chain = self._build_chain(context, input)
        token_usage_callback = TokenUsageCallback()

        start_time = time()
        with trace_ai_operation(
            "ai.agent.run",
            {
                "user_id": input.user_id,
                "course_id": input.course_id,
                "model": model_name,
            },
        ) as span:
            response = await chain.ainvoke(
                {},
                verbose=True,
                config={
                    "configurable": {"temperature": 0},
                    "callbacks": [token_usage_callback],
                },
            )

            # Add telemetry attributes
            token_usage = token_usage_callback.usage
            add_llm_span_attributes(
                span,
                model=model_name,
                input_tokens=token_usage.input_tokens,
                output_tokens=token_usage.output_tokens,
            )
            await self.subscription_service.update_tokens_used(
                input.user_id, token_usage.compute_total_tokens()
            )

        # Record metrics
        duration_ms = (time() - start_time) * 1000
        record_ai_request(
            model=model_name,
            duration_ms=duration_ms,
            user_plan="free",
            total_tokens=token_usage_callback.usage.compute_total_tokens(),
            has_tool_use=False,
        )

        # Store callback for background tasks
        self._last_token_callback = token_usage_callback
        return response

    def _build_chain(self, context: str, input: GenerationInput) -> Runnable[dict[str, Any], T]:
        parser = PydanticOutputParser(pydantic_object=self.get_pydantic_model())
        system_prompt = self.get_system_prompt(parser.get_format_instructions(), input.num_items)

        logger.debug(f"System prompt: {system_prompt}")
        prompt = ChatPromptTemplate(
            [
                SystemMessage(content=system_prompt),
                HumanMessage(
                    content=f"Generate {input.num_items} items for the following context:\n{context}"
                ),
            ]
        )

        return prompt | self.llm | parser

    def _schedule_background_tasks(
        self,
        background_tasks: BackgroundTasks,
        input: GenerationInput,
        model_name: str,
        response: T,
    ):
        background_tasks.add_task(
            self.track_token_usage,
            input.user_id,
            input.course_id,
            self.get_session_name(),
            model_name,
            self._last_token_callback.usage,
        )
        background_tasks.add_task(
            self._save_to_database,
            input.user_id,
            input.course_id,
            response,
        )

    async def _save_to_database(self, user_id: str, course_id: str, data: T):
        async with async_session() as session:
            repo = LearningActivityRepository(session)
            for item in self.extract_items_for_saving(data):
                try:
                    if not item.is_valid():
                        continue

                    activity = LearningActivityModel(
                        id=item.id,
                        user_id=user_id,
                        course_id=course_id,
                        type=self.get_activity_type(),
                        content=item.model_dump(exclude={"id"}),
                    )
                    await repo.create(activity)
                except Exception as e:
                    logger.error(f"Failed to create {self.get_session_name()}: {e}")
