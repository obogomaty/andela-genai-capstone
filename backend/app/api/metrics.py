from fastapi import APIRouter
from fastapi.responses import PlainTextResponse
from prometheus_client import generate_latest

router = APIRouter(prefix="/metrics", tags=["metrics"])


@router.get(
    "",
    summary="Prometheus metrics scraping endpoint",
    response_class=PlainTextResponse,
)
async def metrics_endpoint():
    return generate_latest()
