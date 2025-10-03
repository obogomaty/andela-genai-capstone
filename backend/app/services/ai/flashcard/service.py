from typing import final, Any, override
from time import time

from langchain_core.language_models import BaseChatModel
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import Runnable
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_core.documents import Document as LangchainDocument

from pydantic import BaseModel, Field
from pydantic.json_schema import SkipJsonSchema

from fastapi import BackgroundTasks

from loguru import logger
from app.config import AppSettings
from app.utils import generate_uuid
from app.models import Flashcard as ModelFlashcard
from app.repositories import CourseRepository, AITokenTrackerRepository, FlashcardRepository
from app.services import DocumentService
from app.services.ai.utils import TokenUsageCallback, TokenUsageTrackerMixin
from app.database import async_session

from app.telemetry.metrics import record_ai_request
from app.telemetry.tracing import trace_ai_operation, add_llm_span_attributes

from .prompts import get_system_prompt

from enum import StrEnum


class Difficulty(StrEnum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class Flashcard(BaseModel):
    question: str | None = Field(None, description="The question of the flashcard")
    answer: str | None = Field(None, description="The answer to the flashcard")
    difficulty: Difficulty | None = Field(None, description="The difficulty level of the flashcard")
    topic: str | None = Field(None, description="An optional topic of the flashcard")
    id: SkipJsonSchema[str | None] = Field(
        None, description="Flashcard ID passed on to the persistence layer"
    )

    @override
    def model_post_init(
        self,
        context: Any,
    ) -> None:
        logger.debug("Create id for flashcard", question=self.question)
        self.id = generate_uuid()

    def to_model(self, user_id: str, course_id: str) -> ModelFlashcard | None:
        if self.question is None or self.answer is None:
            logger.info("Flashcard is missing question or answer", card=self)
            return None

        return ModelFlashcard(
            id=self.id,
            user_id=user_id,
            course_id=course_id,
            question=self.question,
            answer=self.answer,
            difficulty=self.difficulty,
            topic=self.topic,
        )


class FlashcardDeck(BaseModel):
    cards: list[Flashcard]


@final
class FlashcardGenerator(TokenUsageTrackerMixin):
    def __init__(
        self,
        *,
        settings: AppSettings,
        chat_model: BaseChatModel,
        course_repo: CourseRepository,
        flashcard_repo: FlashcardRepository,
        document_service: DocumentService,
        token_tracker_repo: AITokenTrackerRepository,
    ):
        self.settings = settings
        self.course_repo = course_repo
        self.flashcard_repo = flashcard_repo
        self.token_tracker_repo = token_tracker_repo
        self.document_service = document_service
        self.llm = chat_model

    async def generate(
        self,
        user_id: str,
        course_id: str,
        document_ids: list[str],
        background_tasks: BackgroundTasks,
    ) -> FlashcardDeck:
        logger.info(f"Generating flashcards for course {course_id} for user {user_id}")
        course = await self.course_repo.get_by_id_and_user(course_id, user_id)
        if not course:
            raise ValueError("Course not found")

        model_name = getattr(self.llm, "model", getattr(self.llm, "model_name", "unknown"))

        context = await self.get_context(course_id, document_ids)
        if not context:
            logger.info("Empty context so flashcards cannot be generated")
            return FlashcardDeck(cards=[])

        chain = self.build_chain(context)
        token_usage_callback = TokenUsageCallback()

        start_time = time()
        with trace_ai_operation(
            "ai.agent.run",
            {
                "user_id": user_id,
                "course_id": course_id,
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
            user_id,
            course_id,
            "flashcard",
            model_name,
            token_usage_callback.usage,
        )
        background_tasks.add_task(
            self.save_flashcards,
            user_id,
            course_id,
            resp,
        )

        # logger.debug(resp)

        return resp

    def build_chain(self, context: str) -> Runnable[dict[str, Any], FlashcardDeck]:
        parser = PydanticOutputParser(pydantic_object=FlashcardDeck)
        system_prompt = get_system_prompt(parser.get_format_instructions(), 10)

        prompt = ChatPromptTemplate(
            [
                SystemMessage(content=system_prompt),
                HumanMessage(content=f"Generate flashcards for the following context:\n{context}"),
            ]
        )

        return prompt | self.llm | parser

    async def get_context(self, course_id: str, document_ids: list[str]) -> str:
        # TODO: Think of the context window size, a batching strategy could be helpful here
        contents: list[LangchainDocument] = await self.document_service.get_documents_contents(
            course_id, document_ids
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

    async def save_flashcards(
        self,
        user_id: str,
        course_id: str,
        deck: FlashcardDeck,
    ):
        async with async_session() as session:
            repo = FlashcardRepository(session)
            for card in deck.cards:
                try:
                    model = card.to_model(user_id, course_id)

                    if model is None:
                        continue

                    await repo.create(model)
                except Exception as e:
                    logger.error(f"Failed to create flashcard: {e}")
