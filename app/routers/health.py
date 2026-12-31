"""Health check endpoints for container and load balancer probes."""

from fastapi import APIRouter, HTTPException, Request, status

from app.config import Settings
from app.database import TaskRepository
from app.schemas import HealthResponse

router = APIRouter(tags=["Health"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Service health check",
)
def health_check(request: Request) -> HealthResponse:
    """Return service and database health status."""
    settings: Settings = request.app.state.settings
    repo: TaskRepository = request.app.state.repo

    db_ok = repo.check_connection()
    if not db_ok:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database connection failed.",
        )

    return HealthResponse(
        status="ok",
        app=settings.app_name,
        environment=settings.app_env,
        version=settings.app_version,
        database="ok",
    )
