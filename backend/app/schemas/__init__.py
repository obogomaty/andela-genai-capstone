from typing import Any
from pydantic import BaseModel, Field

from .learning import Flashcard, FlashcardDeck
from .chat import ChatRequest, ChatResponse

__all__ = ["Flashcard", "FlashcardDeck", "ChatRequest", "ChatResponse"]


class ErrorResponse(BaseModel):
    """A consistent model for all API error responses."""

    code: str | None = Field(None, description="Optional error code")
    message: str
    details: Any | None = None
