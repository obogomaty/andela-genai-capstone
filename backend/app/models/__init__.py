# Import all models to ensure they're registered with SQLModel metadata
from .user import User
from .auth_token import AuthToken
from .document import Document
from .base import BaseModel
from .flashcard import Flashcard

__all__ = [
    "User",
    "AuthToken",
    "Document",
    "BaseModel",
    "Flashcard",
]
