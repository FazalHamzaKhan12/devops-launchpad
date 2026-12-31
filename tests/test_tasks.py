"""Unit tests for the Task CRUD endpoints."""

from fastapi.testclient import TestClient


def test_create_and_get_task(client: TestClient) -> None:
    create_response = client.post(
        "/api/v1/tasks",
        json={
            "title": "Configure EC2 firewall",
            "description": "Allow inbound SSH (22) and HTTP/API traffic.",
            "priority": "high",
        },
    )
    assert create_response.status_code == 201
    created = create_response.json()
    assert created["id"] == 1
    assert created["title"] == "Configure EC2 firewall"
    assert created["priority"] == "high"
    assert created["completed"] is False

    get_response = client.get(f"/api/v1/tasks/{created['id']}")
    assert get_response.status_code == 200
    assert get_response.json()["id"] == created["id"]


def test_list_tasks_and_filters(client: TestClient) -> None:
    client.post("/api/v1/tasks", json={"title": "Low task", "priority": "low", "completed": False})
    client.post("/api/v1/tasks", json={"title": "High done", "priority": "high", "completed": True})
    client.post("/api/v1/tasks", json={"title": "High open", "priority": "high", "completed": False})

    all_tasks = client.get("/api/v1/tasks").json()
    assert len(all_tasks) == 3

    completed_tasks = client.get("/api/v1/tasks", params={"completed": True}).json()
    assert len(completed_tasks) == 1
    assert completed_tasks[0]["title"] == "High done"

    high_open = client.get("/api/v1/tasks", params={"priority": "high", "completed": False}).json()
    assert len(high_open) == 1
    assert high_open[0]["title"] == "High open"


def test_update_task_partial(client: TestClient) -> None:
    created = client.post(
        "/api/v1/tasks",
        json={"title": "Build Docker image", "priority": "medium"},
    ).json()

    patch_response = client.patch(
        f"/api/v1/tasks/{created['id']}",
        json={"completed": True, "priority": "high"},
    )
    assert patch_response.status_code == 200
    updated = patch_response.json()
    assert updated["title"] == "Build Docker image"
    assert updated["completed"] is True
    assert updated["priority"] == "high"


def test_delete_task(client: TestClient) -> None:
    created = client.post("/api/v1/tasks", json={"title": "Temporary task"}).json()

    delete_response = client.delete(f"/api/v1/tasks/{created['id']}")
    assert delete_response.status_code == 204

    get_response = client.get(f"/api/v1/tasks/{created['id']}")
    assert get_response.status_code == 404


def test_not_found_errors(client: TestClient) -> None:
    assert client.get("/api/v1/tasks/999").status_code == 404
    assert client.patch("/api/v1/tasks/999", json={"completed": True}).status_code == 404
    assert client.delete("/api/v1/tasks/999").status_code == 404


def test_validation_error_on_empty_title(client: TestClient) -> None:
    response = client.post("/api/v1/tasks", json={"title": ""})
    assert response.status_code == 422
