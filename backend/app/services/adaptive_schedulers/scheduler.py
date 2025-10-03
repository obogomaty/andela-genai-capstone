from abc import ABC, abstractmethod
from app.models import LearningActivityReview as Review, LearningActivityState as State


class Scheduler(ABC):
    """Abstract base class for scheduling algorithms."""

    @abstractmethod
    def update_state(self, state: State, review: Review) -> State:
        pass
