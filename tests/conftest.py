"""Shared pytest fixtures for API tests."""

from collections.abc import Iterator
from pathlib import Path

from fastapi.testclient import TestClient
import pytest

from app.config import Settings
from app.main import create_app


@pytest.fixture
def client(tmp_path: Path) -> Iterator[TestClient]:
    """Provide a TestClient backed by an isolated temporary SQLite database."""
    test_db = tmp_path / "test_tasks.db"
    settings = Settings(
        app_name="Task Manager API Test",
        app_env="test",
        app_version="1.0.0-test",
        log_level="warning",
        database_path=str(test_db),
    )
    app = create_app(settings=settings)
    with TestClient(app) as test_client:
        yield test_client
