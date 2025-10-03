from enum import StrEnum
from typing import override, Any

from pydantic import BaseModel, Field, ConfigDict
from pydantic.json_schema import SkipJsonSchema
from loguru import logger

from app.utils import generate_uuid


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
    cards: list[Flashcard]
