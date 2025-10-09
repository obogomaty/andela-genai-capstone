from typing import final, override

from app.enums import LearningActivityType
from app.schemas.learning import FlashcardDeck, Flashcard
from app.services.ai.generators.base import BaseGenerator

from .prompts import get_system_prompt


@final
class FlashcardGenerator(BaseGenerator[FlashcardDeck]):
    @override
    def get_system_prompt(self, format_instructions: str, num_items: int) -> str:
        return get_system_prompt(format_instructions, num_items)

    @override
    def get_pydantic_model(self) -> type[FlashcardDeck]:
        return FlashcardDeck

    @override
    def get_activity_type(self) -> LearningActivityType:
        return LearningActivityType.FLASHCARD

    @override
    def get_session_name(self) -> str:
        return "flashcard"

    @override
    def extract_items_for_saving(self, output: FlashcardDeck) -> list[Flashcard]:
        return output.items

    @override
    def get_empty_response(self) -> FlashcardDeck:
        return FlashcardDeck(items=[])
