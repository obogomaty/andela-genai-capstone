# Import all models to ensure they're registered with SQLModel metadata
from .user import User
from .auth_token import AuthToken
from .document import Document
from .base import BaseModel
from .flashcard import Flashcard
from .course import Course
from .ai_token_tracker import AITokenTracker

__all__ = [
    "User",
    "AuthToken",
    "Course",
    "Document",
    "BaseModel",
    "Flashcard",
    "AITokenTracker",
]
