from enum import StrEnum
from typing import override, Any

from pydantic import BaseModel, Field, ConfigDict
from pydantic.json_schema import SkipJsonSchema
from loguru import logger

from app.utils import generate_uuid
from app.models import User


class Difficulty(StrEnum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class LearningActivity(BaseModel):
    pass


class Flashcard(LearningActivity):
    question: str | None = Field(None, description="The question of the flashcard")
    answer: str | None = Field(None, description="The answer to the flashcard")
    difficulty: Difficulty | None = Field(None, description="The difficulty level of the flashcard")
    topic: str | None = Field(None, description="An optional topic of the flashcard")
    id: SkipJsonSchema[str | None] = Field(
        None, description="Flashcard ID passed on to the persistence layer"
    )

    model_config = ConfigDict(extra="ignore")

    @override
    def model_post_init(
        self,
        context: Any,
    ) -> None:
        if self.id is None:
            logger.debug("Create id for flashcard", question=self.question)
            self.id = generate_uuid()

    def is_valid(self) -> bool:
        if self.question is None or self.answer is None:
            logger.info("Flashcard is missing question or answer", card=self)
            return False

        return True


class FlashcardDeck(BaseModel):
    items: list[Flashcard]


class MCQChoice(BaseModel):
    text: str | None = Field(None, description="The choice for the multiple choice question")
    is_correct: bool | None = Field(None, description="Whether the choice is correct")


class MCQ(LearningActivity):
    id: SkipJsonSchema[str | None] = Field(
        None, description="ID passed on to the persistence layer"
    )
    question: str | None = Field(None, description="Clear, concise question stem")
    choices: list[MCQChoice] | None = Field(
        None, description="The choices for the multiple choice question"
    )

    @override
    def model_post_init(
        self,
        context: Any,
    ) -> None:
        if self.id is None:
            logger.debug("Create id for mcq", question=self.question)
            self.id = generate_uuid()

    def is_valid(self) -> bool:
        # if self.question is None or self.answer is None:
        #     logger.info("Flashcard is missing question or answer", card=self)
        #     return False

        return True


class MCQList(BaseModel):
    items: list[MCQ]


class FillInTheBlankQuestion(LearningActivity):
    id: SkipJsonSchema[str | None] = Field(
        None, description="ID passed on to the persistence layer"
    )
    difficulty: Difficulty | None = Field(None, description="The difficulty level of the flashcard")
    question: str | None = Field(None, description="Clear, concise question stem")
    answer: str | None = Field(None, description="The answer for the fill-in-the-blank question")

    @override
    def model_post_init(
        self,
        context: Any,
    ) -> None:
        if self.id is None:
            logger.debug("Create id for fill-in-the-blank question", item=self.question)
            self.id = generate_uuid()

    def is_valid(self) -> bool:
        if self.question is None or self.answer is None:
            logger.info("Fill-in-the-blank question is missing question or answer", item=self)
            return False

        return True


class FillInTheBlankQuestionList(BaseModel):
    items: list[FillInTheBlankQuestion]


class TrueFalseQuestion(LearningActivity):
    id: SkipJsonSchema[str | None] = Field(
        None, description="ID passed on to the persistence layer"
    )
    difficulty: Difficulty | None = Field(None, description="The difficulty level")
    statement: str | None = Field(None, description="Clear, complete statement to evaluate")
    is_true: bool | None = Field(None, description="The answer for the true/false question")
    correction: str | None = Field(None, description="Explanation for why false (null if true")

    @override
    def model_post_init(
        self,
        context: Any,
    ) -> None:
        if self.id is None:
            logger.debug("Create id for fill-in-the-blank question", item=self)
            self.id = generate_uuid()

    def is_valid(self) -> bool:
        if self.statement is None or self.is_true is None:
            logger.info("True/False question is missing statement or answer", item=self)
            return False

        return True


class TrueFalseQuestionList(BaseModel):
    items: list[TrueFalseQuestion]


class GenerationInput(BaseModel):
    user: User
    user_id: str = Field(..., description="The ID of the user")
    course_id: str = Field(..., description="The ID of the course")
    document_ids: list[str] = Field(..., description="The IDs of the documents")
    num_items: int = Field(default=10, description="The number of items to generate")
