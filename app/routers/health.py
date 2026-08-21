"""Service liveness endpoint."""

from fastapi import APIRouter

from app.config import settings
from app.schemas import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", summary="Service health check")
def health() -> HealthResponse:
    """Report that the service is running, along with its version."""
    return HealthResponse(status="ok", version=settings.version)
