from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, BackgroundTasks
from pydantic import BaseModel, EmailStr, Field

from app.config import AppSettings, get_settings
from app.dependencies import get_auth_service
from app.services import AuthService


router = APIRouter(prefix="/auth", tags=["auth"])

settings = get_settings()


class LoginRequest(BaseModel):
    email: Annotated[EmailStr, Field("learner@studynotes.ai")]


class LoginResponse(BaseModel):
    message: str
    token: str | None = Field(None, description="The token when the app is in demo mode")


class VerifyRequest(BaseModel):
    token: str = Field(..., description="The login token", min_length=1, max_length=1000)


class VerifyResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int = Field(
        settings.ACCESS_TOKEN_EXPIRY_SECONDS,
        description="The number of seconds until the token expires",
    )


@router.post(
    "/login",
    summary="Request a one-time use login token",
    description=f"The requested login token expires in {settings.ACCESS_TOKEN_EXPIRY_SECONDS} seconds",
    response_model=LoginResponse,
)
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


@router.post("/verify", summary="Verify the login token", response_model=VerifyResponse)
async def verify_token(
    data: VerifyRequest, auth_service: Annotated[AuthService, Depends(get_auth_service)]
):
    jwt_token = await auth_service.verify_token(data.token)

    if not jwt_token:
        raise HTTPException(status_code=400, detail="Invalid or expired token")

    return VerifyResponse(
        access_token=jwt_token, token_type="bearer", expires_in=settings.ACCESS_TOKEN_EXPIRY_SECONDS
    )
