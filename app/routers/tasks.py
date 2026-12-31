"""REST API endpoints for managing tasks."""

from fastapi import APIRouter, HTTPException, Query, Request, Response, status

from app.database import TaskRepository
from app.schemas import TaskCreate, TaskPriority, TaskResponse, TaskUpdate

router = APIRouter(prefix="/api/v1/tasks", tags=["Tasks"])


def _get_repo(request: Request) -> TaskRepository:
    return request.app.state.repo


@router.get("", response_model=list[TaskResponse], summary="List tasks")
def list_tasks(
    request: Request,
    completed: bool | None = Query(default=None, description="Filter by completion status"),
    priority: TaskPriority | None = Query(default=None, description="Filter by priority"),
) -> list[TaskResponse]:
    """Return all tasks, optionally filtered by completion status or priority."""
    return _get_repo(request).list_tasks(completed=completed, priority=priority)


@router.post(
    "",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a task",
)
def create_task(payload: TaskCreate, request: Request) -> TaskResponse:
    """Create and persist a new task."""
    return _get_repo(request).create(payload)


@router.get("/{task_id}", response_model=TaskResponse, summary="Get a task by ID")
def get_task(task_id: int, request: Request) -> TaskResponse:
    """Retrieve a single task by its ID."""
    task = _get_repo(request).get(task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task {task_id} not found.",
        )
    return task


@router.patch("/{task_id}", response_model=TaskResponse, summary="Update a task")
def update_task(task_id: int, payload: TaskUpdate, request: Request) -> TaskResponse:
    """Partially update an existing task."""
    task = _get_repo(request).update(task_id, payload)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task {task_id} not found.",
        )
    return task


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a task",
)
def delete_task(task_id: int, request: Request) -> Response:
    """Delete a task by its ID."""
    deleted = _get_repo(request).delete(task_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task {task_id} not found.",
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
