from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, BackgroundTasks
from pydantic import BaseModel, EmailStr, Field

from app.config import AppSettings, get_settings
from app.dependencies import get_auth_service
from app.services import AuthService


router = APIRouter(prefix="/auth", tags=["auth"])


class LoginRequest(BaseModel):
    email: EmailStr


class LoginResponse(BaseModel):
    message: str
    token: str | None = Field(None, description="The token when the app is in demo mode")


class VerifyRequest(BaseModel):
    token: str = Field(..., min_length=1, max_length=1000)


@router.post("/login", summary="Request a login link", response_model=LoginResponse)
async def request_login(
    data: LoginRequest,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
    settings: Annotated[AppSettings, Depends(get_settings)],
    request: Request,
    background_tasks: BackgroundTasks,
):
    base_url = f"{request.url.scheme}://{request.url.netloc}"
    token = await auth_service.request_login(data.email, base_url, background_tasks)

    if not token:
        raise HTTPException(status_code=500, detail="Failed to send login email")

    if settings.DEMO_MODE:
        return LoginResponse(token=token, message="Login email sent")

    return LoginResponse(message="Login email sent")


@router.post("/verify")
async def verify_token(
    data: VerifyRequest, auth_service: Annotated[AuthService, Depends(get_auth_service)]
):
    jwt_token = await auth_service.verify_token(data.token)

    if not jwt_token:
        raise HTTPException(status_code=400, detail="Invalid or expired token")

    return {"access_token": jwt_token, "token_type": "bearer"}
