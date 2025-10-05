from typing import final, Any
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
from app.models import LearningActivity
from app.repositories import (
    CourseRepository,
    AITokenTrackerRepository,
    LearningActivityRepository,
)
from app.services import DocumentService
from app.services.ai.utils import TokenUsageCallback, TokenUsageTrackerMixin
from app.database import async_session
from app.enums import LearningActivityType
from app.schemas.learning import FlashcardDeck, GenerationInput

from app.telemetry.metrics import record_ai_request
from app.telemetry.tracing import trace_ai_operation, add_llm_span_attributes

from .prompts import get_system_prompt


@final
class FlashcardGenerator(TokenUsageTrackerMixin):
    def __init__(
        self,
        *,
        settings: AppSettings,
        chat_model: BaseChatModel,
        course_repo: CourseRepository,
        document_service: DocumentService,
        token_tracker_repo: AITokenTrackerRepository,
    ):
        self.settings = settings
        self.course_repo = course_repo
        self.token_tracker_repo = token_tracker_repo
        self.document_service = document_service
        self.llm = chat_model

    async def generate(
        self,
        input: GenerationInput,
        background_tasks: BackgroundTasks,
    ) -> FlashcardDeck:
        logger.info(f"Generating flashcards for course {input.course_id} for user {input.user_id}")
        course = await self.course_repo.get_by_id_and_user(input.course_id, input.user_id)
        if not course:
            raise ValueError("Course not found")

        model_name = getattr(self.llm, "model", getattr(self.llm, "model_name", "unknown"))

        context = await self.get_context(input)
        if not context:
            logger.info("Empty context so flashcards cannot be generated")
            return FlashcardDeck(cards=[])

        chain = self.build_chain(context, input=input)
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
            resp = await chain.ainvoke(
                {},
                verbose=True,
                config={
                    "configurable": {"temperature": 0},
                    "callbacks": [token_usage_callback],
                },
            )

            token_usage = token_usage_callback.usage
            add_llm_span_attributes(
                span,
                model=model_name,
                input_tokens=token_usage.input_tokens,
                output_tokens=token_usage.output_tokens,
            )
        duration_ms = (time() - start_time) * 1000

        record_ai_request(
            model=model_name,
            duration_ms=duration_ms,
            user_plan="free",
            total_tokens=token_usage_callback.usage.compute_total_tokens(),
            has_tool_use=False,
        )

        background_tasks.add_task(
            self.track_token_usage,
            input.user_id,
            input.course_id,
            "flashcard",
            model_name,
            token_usage_callback.usage,
        )
        background_tasks.add_task(
            self.save,
            input.user_id,
            input.course_id,
            resp,
        )

        # logger.debug(resp)

        return resp

    def build_chain(
        self, context: str, input: GenerationInput
    ) -> Runnable[dict[str, Any], FlashcardDeck]:
        parser = PydanticOutputParser(pydantic_object=FlashcardDeck)
        system_prompt = get_system_prompt(parser.get_format_instructions(), input.num_items)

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

    async def get_context(self, input: GenerationInput) -> str:
        # TODO: Think of the context window size, a batching strategy could be helpful here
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

    async def save(
        self,
        user_id: str,
        course_id: str,
        deck: FlashcardDeck,
    ):
        async with async_session() as session:
            repo = LearningActivityRepository(session)
            for card in deck.cards:
                try:
                    if not card.is_valid():
                        continue

                    e = LearningActivity(
                        id=card.id,
                        user_id=user_id,
                        course_id=course_id,
                        type=LearningActivityType.FLASHCARD,
                        content=card.model_dump(exclude={"id"}),
                    )
                    await repo.create(e)
                except Exception as e:
                    logger.error(f"Failed to create flashcard: {e}")
