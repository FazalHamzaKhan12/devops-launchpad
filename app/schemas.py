"""Pydantic schemas for request validation and response serialization."""

from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class TaskPriority(StrEnum):
    """Supported priority levels for a task."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class TaskCreate(BaseModel):
    """Payload for creating a new task."""

    title: str = Field(..., min_length=1, max_length=120, examples=["Set up EC2 instance"])
    description: str | None = Field(
        default=None,
        max_length=1000,
        examples=["Provision Ubuntu 24.04 EC2 instance and install Docker."],
    )
    priority: TaskPriority = Field(default=TaskPriority.MEDIUM)
    completed: bool = Field(default=False)


class TaskUpdate(BaseModel):
    """Payload for partially updating an existing task."""

    title: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    priority: TaskPriority | None = None
    completed: bool | None = None


class TaskResponse(BaseModel):
    """Representation of a task returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    priority: TaskPriority
    completed: bool
    created_at: datetime
    updated_at: datetime


class HealthResponse(BaseModel):
    """Representation of the service health check response."""

    status: str
    app: str
    environment: str
    version: str
    database: str
