from typing import Optional

from fastapi import APIRouter, Depends
from pydantic import BaseModel, EmailStr

from app.dependencies import get_current_user
from app.models.user import User


router = APIRouter(prefix="/users", tags=["user"])


class UserInfo(BaseModel):
    id: str
    email: EmailStr
    name: Optional[str] = None
    is_active: bool
    is_verified: bool


@router.get("/me", response_model=UserInfo)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    return UserInfo.model_validate(current_user.model_dump())
