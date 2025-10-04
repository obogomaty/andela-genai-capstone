from pydantic import BaseModel, Field

from app.enums import ChatPersona


class ChatRequest(BaseModel):
    thread_id: str | None = Field(
        None,
        description="The ID of the chat thread. If not provided, a new thread will be created.",
        examples=[""],
    )
    message: str = Field(..., min_length=1, max_length=1000, examples=["What are you?"])
    persona: ChatPersona = Field(
        default=ChatPersona.Encouraging, description="The teaching persona to use."
    )


class ChatResponse(BaseModel):
    thread_id: str
    response: str
