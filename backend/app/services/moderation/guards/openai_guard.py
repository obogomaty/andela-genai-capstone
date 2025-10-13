from typing import Literal, override
from openai import AsyncOpenAI

from loguru import logger

from app.config import AppSettings
from ..base import ModerationGuard, ModerationResult


class OpenAIModeration(ModerationGuard):
    """OpenAI Moderation API implementation."""

    def __init__(self, settings: AppSettings):
        sts = settings.moderation

        self.model = sts.OPENAI_GUARD_MODEL
        self.client = AsyncOpenAI(
            api_key=sts.OPENAI_API_KEY.get_secret_value(),
            base_url="https://api.openai.com/v1",
        )

    @override
    async def moderate(
        self, text: str, role: Literal["user", "assistant"] = "user"
    ) -> ModerationResult:
        try:
            response = await self.client.moderations.create(input=text, model=self.model)
            logger.debug("OpenAI moderation response", response=response)
            result = response.results[0]

            if result.flagged:
                categories = []
                for category, flagged in result.categories.__dict__.items():
                    if flagged:
                        categories.append(category.replace("_", " ").title())

                return ModerationResult(safe=False, categories=categories, raw_response=str(result))
            else:
                return ModerationResult(safe=True, raw_response=str(result))

        except Exception as e:
            logger.error("OpenAI Moderation: ", error=str(e))

            return ModerationResult(safe=True, raw_response="error")

    @override
    def get_name(self) -> str:
        return "openai-moderation"
