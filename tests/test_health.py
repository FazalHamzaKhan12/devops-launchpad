"""Tests for root and health check endpoints."""

from fastapi.testclient import TestClient


def test_root_endpoint(client: TestClient) -> None:
    response = client.get("/")
    assert response.status_code == 200
    body = response.json()
    assert body["app"] == "Task Manager API Test"
    assert body["docs"] == "/docs"
    assert body["health"] == "/health"


def test_health_check_returns_ok(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "app": "Task Manager API Test",
        "environment": "test",
        "version": "1.0.0-test",
        "database": "ok",
    }
