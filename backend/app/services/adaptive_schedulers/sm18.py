from datetime import timedelta
from math import exp, pow
from typing import override

from loguru import logger

from app.models import LearningActivityReview as Review, LearningActivityState as State
from .scheduler import Scheduler


class SM18Scheduler(Scheduler):
    """SM-18 scheduling algorithm."""

    @override
    def update_state(self, state: State, review: Review, d: float = 0.5, g: float = 0.2) -> State:
        stability = state.stability or 2.0
        last_reviewed = state.last_reviewed_at
        now = review.reviewed_at
        grade = review.outcome

        logger.debug(f"Updating state for {now}  lr: {last_reviewed}")
        # Days since last review
        days_since = (now - last_reviewed).days if last_reviewed else 0

        # Retrievability at review time
        retrievability = exp(-pow(days_since / max(1, stability), d))

        if grade >= 3:  # Success
            repetitions = state.repetitions + 1
            stability = stability * (1 + g * (1 - retrievability))
            interval = int(round(stability))
        else:  # Failure
            repetitions = 0
            stability = max(0.5, stability * 0.7)
            interval = 1

        state.stability = stability
        state.retrievability = retrievability
        state.interval = interval
        state.repetitions = repetitions
        # state.last_reviewed = now
        state.next_review = now + timedelta(days=interval)

        return state
