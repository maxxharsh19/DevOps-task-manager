import json

import pytest

from run import app
from app import routes


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Use a temporary JSON file so original application data stays safe.
    test_data_file = tmp_path / "tasks.json"

    test_data_file.write_text(
        json.dumps({
            "tasks": [
                {
                    "id": 1,
                    "title": "Test Task",
                    "description": "Initial test description",
                    "priority": "medium",
                    "status": "todo"
                }
            ]
        }),
        encoding="utf-8"
    )

    monkeypatch.setattr(routes, "DATA_FILE", test_data_file)

    app.config.update(TESTING=True)

    with app.test_client() as test_client:
        yield test_client


def test_get_tasks(client):
    response = client.get("/api/tasks")

    assert response.status_code == 200
    assert response.get_json()["success"] is True
    assert response.get_json()["count"] == 1


def test_create_task(client):
    response = client.post(
        "/api/tasks",
        json={
            "title": "New Test Task",
            "description": "Testing task creation",
            "priority": "high"
        }
    )

    assert response.status_code == 201
    assert response.get_json()["task"]["title"] == "New Test Task"
    assert response.get_json()["task"]["id"] == 2


def test_create_task_without_title(client):
    response = client.post("/api/tasks", json={"title": ""})

    assert response.status_code == 400
    assert response.get_json()["success"] is False


def test_create_task_with_invalid_priority(client):
    response = client.post(
        "/api/tasks",
        json={"title": "Invalid Task", "priority": "urgent"}
    )

    assert response.status_code == 400


def test_update_task(client):
    response = client.put(
        "/api/tasks/1",
        json={
            "title": "Updated Task",
            "description": "Updated description",
            "priority": "high",
            "status": "completed"
        }
    )

    assert response.status_code == 200
    assert response.get_json()["task"]["title"] == "Updated Task"
    assert response.get_json()["task"]["status"] == "completed"


def test_update_task_with_empty_title(client):
    response = client.put(
        "/api/tasks/1",
        json={"title": ""}
    )

    assert response.status_code == 400


def test_update_task_with_invalid_status(client):
    response = client.put(
        "/api/tasks/1",
        json={"status": "invalid"}
    )

    assert response.status_code == 400


def test_update_missing_task(client):
    response = client.put("/api/tasks/999", json={"title": "Missing"})

    assert response.status_code == 404


def test_delete_task(client):
    response = client.delete("/api/tasks/1")

    assert response.status_code == 200
    assert response.get_json()["success"] is True

    remaining = client.get("/api/tasks").get_json()
    assert remaining["count"] == 0


def test_delete_missing_task(client):
    response = client.delete("/api/tasks/999")

    assert response.status_code == 404
