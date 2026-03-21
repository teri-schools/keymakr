"""Unit tests for Task Manager HTTP API."""

from fastapi.testclient import TestClient


def test_get_tasks_empty(client: TestClient) -> None:
    r = client.get("/tasks")
    assert r.status_code == 200
    assert r.json() == {}


def test_create_task_returns_201_and_body(client: TestClient) -> None:
    payload = {
        "title": "Buy milk",
        "description": "2L",
        "state": "pending",
    }
    r = client.post("/create_task", json=payload)
    assert r.status_code == 201
    data = r.json()
    assert data["id"] == 1
    assert data["title"] == "Buy milk"
    assert data["description"] == "2L"
    assert data["state"] == "pending"


def test_get_tasks_after_create(client: TestClient) -> None:
    client.post(
        "/create_task",
        json={"title": "A", "description": "d", "state": "in_progress"},
    )
    r = client.get("/tasks")
    assert r.status_code == 200
    body = r.json()
    assert body == {
        "1": {
            "title": "A",
            "description": "d",
            "state": "in_progress",
            "id": 1,
        }
    }


def test_create_task_default_state_pending(client: TestClient) -> None:
    r = client.post(
        "/create_task",
        json={"title": "No state", "description": "x"},
    )
    assert r.status_code == 201
    assert r.json()["state"] == "pending"


def test_create_task_invalid_state_422(client: TestClient) -> None:
    r = client.post(
        "/create_task",
        json={"title": "t", "description": "d", "state": "not_a_real_status"},
    )
    assert r.status_code == 422


def test_create_task_missing_field_422(client: TestClient) -> None:
    r = client.post("/create_task", json={"title": "only title"})
    assert r.status_code == 422


def test_update_task_success(client: TestClient) -> None:
    client.post(
        "/create_task",
        json={"title": "Old", "description": "old desc", "state": "pending"},
    )
    r = client.put(
        "/update_task/1",
        json={"title": "New", "state": "completed"},
    )
    assert r.status_code == 200
    data = r.json()
    assert data["title"] == "New"
    assert data["description"] == "old desc"
    assert data["state"] == "completed"
    assert data["id"] == 1


def test_update_task_partial_only_description(client: TestClient) -> None:
    client.post(
        "/create_task",
        json={"title": "T", "description": "D", "state": "pending"},
    )
    r = client.put("/update_task/1", json={"description": "D2"})
    assert r.status_code == 200
    assert r.json()["title"] == "T"
    assert r.json()["description"] == "D2"


def test_update_task_not_found(client: TestClient) -> None:
    r = client.put("/update_task/99", json={"title": "x"})
    assert r.status_code == 404
    assert r.json()["detail"] == "Task not found"


def test_delete_task_success(client: TestClient) -> None:
    client.post(
        "/create_task",
        json={"title": "x", "description": "y", "state": "pending"},
    )
    r = client.delete("/delete_task/1")
    assert r.status_code == 204
    assert r.content == b""


def test_delete_task_not_found(client: TestClient) -> None:
    r = client.delete("/delete_task/42")
    assert r.status_code == 404
    assert r.json()["detail"] == "Task not found"


def test_delete_removes_from_list(client: TestClient) -> None:
    client.post(
        "/create_task",
        json={"title": "x", "description": "y", "state": "pending"},
    )
    client.delete("/delete_task/1")
    r = client.get("/tasks")
    assert r.json() == {}
