from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.enums import SubscriptionPlan

router = APIRouter(prefix="/subscription-plans", tags=["subscription plans"])


class SubscriptionPlanInfo(BaseModel):
    name: SubscriptionPlan = Field(..., description="The name of the subscription plan")


@router.get(
    "", summary="Get available subscription plans", response_model=list[SubscriptionPlanInfo]
)
async def get_available_subscription_plans():
    return [SubscriptionPlanInfo(name=item) for item in SubscriptionPlan]
