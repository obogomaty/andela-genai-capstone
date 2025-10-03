from typing import Any
from pydantic import BaseModel, Field

from .learning import Flashcard, FlashcardDeck


__all__ = ["Flashcard", "FlashcardDeck"]


class ErrorResponse(BaseModel):
    """A consistent model for all API error responses."""

    code: str | None = Field(None, description="Optional error code")
    message: str
    details: Any | None = None
