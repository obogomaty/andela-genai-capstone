# Import all models to ensure they're registered with SQLModel metadata
from .user import User
from .auth_token import AuthToken
from .document import Document
from .base import BaseModel
from .course import Course
from .ai_token_tracker import AITokenTracker
from .chat_thread import ChatThread

from .learning.collection import Collection as LearningActivityCollection
from .learning.activity import Activity as LearningActivity
from .learning.state import State as LearningActivityState
from .learning.review import Review as LearningActivityReview

__all__ = [
    "User",
    "AuthToken",
    "Course",
    "Document",
    "BaseModel",
    "AITokenTracker",
    "LearningActivityCollection",
    "LearningActivity",
    "LearningActivityState",
    "LearningActivityReview",
    "ChatThread",
]
