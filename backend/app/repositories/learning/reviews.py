from sqlalchemy.ext.asyncio import AsyncSession

from app.models import LearningActivityReview
from ..base import GenericRepository


class ReviewRepository(GenericRepository[LearningActivityReview]):
    def __init__(self, session: AsyncSession):
        super().__init__(LearningActivityReview, session)
