from typing import Any, Optional
from pydantic import BaseModel, Field


class ErrorResponse(BaseModel):
    """A consistent model for all API error responses."""

    code: Optional[str] = Field(None, description="Optional error code")
    message: str
    details: Optional[Any] = None
