from typing import Annotated
from datetime import datetime

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, EmailStr

from app.dependencies import get_current_user, get_user_service
from app.enums import SubscriptionPlan
from app.services import UserService
from app.models import User
from app.utils.rate_limiting import conditional_limiter

router = APIRouter(prefix="/users", tags=["user"])


class UserInfo(BaseModel):
    id: str
    email: EmailStr
    name: str | None = None
    plan: SubscriptionPlan
    educational_level: str | None = None
    last_login: datetime | None = None
    needs_onboarding: bool = False


class UserUpdateRequest(BaseModel):
    email: EmailStr | None = None
    name: str | None = None
    educational_level: str | None = None
    plan: SubscriptionPlan


def create_user_info(user: User) -> UserInfo:
    data = UserInfo.model_validate(user.model_dump())
    data.needs_onboarding = user.needs_onboarding()

    return data


@router.get("/me", summary="Get current user", response_model=UserInfo)
@conditional_limiter("20/minute")
async def get_current_user_info(
    request: Request, current_user: Annotated[User, Depends(get_current_user)]
):
    return create_user_info(current_user)


@router.put("/me", summary="Update current user", response_model=UserInfo)
async def update_user(
    user_data: UserUpdateRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    user_service: Annotated[UserService, Depends(get_user_service)],
):
    updated = await user_service.update_user(current_user.id, user_data.model_dump())
    return create_user_info(updated)


@router.post("/agree_to_terms", summary="Agree to terms", status_code=204)
async def agree_to_terms(
    current_user: Annotated[User, Depends(get_current_user)],
    user_service: Annotated[UserService, Depends(get_user_service)],
):
    await user_service.agree_to_terms(current_user.id)
