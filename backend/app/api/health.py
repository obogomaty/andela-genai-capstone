from typing import Annotated

from fastapi import APIRouter, Depends, Response, status

from app.logger import logger
from app.services import HealthService
from app.dependencies import get_health_service

router = APIRouter(prefix="/health", tags=["health"])


@router.get("", summary="An alias for the readiness check")
@router.get("/ready", summary="Checks if the application instance is ready to serve traffic")
async def readiness_check(
    response: Response, service: Annotated[HealthService, Depends(get_health_service)]
):
    logger.info("Health check endpoint called")

    response.status_code = status.HTTP_200_OK
    report = await service.run_readiness_checks()

    if report["status"] != "healthy":
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE

    return report


@router.get("/live", summary="Check if the application instance is alive")
async def live_check(service: Annotated[HealthService, Depends(get_health_service)]):
    return await service.run_liveness_checks()
