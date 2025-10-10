from typing import final, override

from app.enums import LearningActivityType
from app.schemas.learning import MCQList, MCQ
from app.services.ai.generators.base import BaseGenerator

from .prompts import get_system_prompt


@final
class MCQGenerator(BaseGenerator[MCQList]):
    @override
    def get_system_prompt(self, format_instructions: str, num_items: int) -> str:
        return get_system_prompt(format_instructions, num_items)

    @override
    def get_pydantic_model(self) -> type[MCQList]:
        return MCQList

    @override
    def get_activity_type(self) -> LearningActivityType:
        return LearningActivityType.MULTIPLE_CHOICE_QUESTION

    @override
    def get_session_name(self) -> str:
        return "mcq"

    @override
    def extract_items_for_saving(self, output: MCQList) -> list[MCQ]:
        return output.items

    @override
    def get_empty_response(self) -> MCQList:
        return MCQList(items=[])
