from typing import final, override

from app.enums import LearningActivityType
from app.schemas.learning import FillInTheBlankQuestion, FillInTheBlankQuestionList
from app.services.ai.generators.base import BaseGenerator

from .prompts import get_system_prompt


@final
class FillInTheBlankQuestionGenerator(BaseGenerator[FillInTheBlankQuestionList]):
    @override
    def get_system_prompt(self, format_instructions: str, num_items: int) -> str:
        return get_system_prompt(format_instructions, num_items)

    @override
    def get_pydantic_model(self) -> type[FillInTheBlankQuestionList]:
        return FillInTheBlankQuestionList

    @override
    def get_activity_type(self) -> LearningActivityType:
        return LearningActivityType.FILL_IN_THE_BLANK

    @override
    def get_session_name(self) -> str:
        return "fitb"

    @override
    def extract_items_for_saving(
        self, output: FillInTheBlankQuestionList
    ) -> list[FillInTheBlankQuestion]:
        return output.items

    @override
    def get_empty_response(self) -> FillInTheBlankQuestionList:
        return FillInTheBlankQuestionList(items=[])
