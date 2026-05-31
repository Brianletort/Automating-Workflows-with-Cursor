################################################################################################################
# tests/test_tasks_recent.py
# Cover the /tasks/recent endpoint. Returns tasks created within the last N
# days (default 7) so the dashboard can show a recent-activity panel.
################################################################################################################

################################################################################################################
# Step 1 - Import required libraries
################################################################################################################
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from fastapi import status
from fastapi.testclient import TestClient

from app.main import app
from app.models import Task
from app.store import get_store
################################################################################################################


################################################################################################################
# Step 2 - Empty store -> empty list
################################################################################################################
def test_recent_returns_empty_on_empty_store(client: TestClient) -> None:
    response = client.get("/tasks/recent")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == []
################################################################################################################


################################################################################################################
# Step 3 - Tasks within the window are included
################################################################################################################
def test_recent_includes_tasks_within_window(client: TestClient) -> None:
    create = client.post("/tasks", json={"title": "Fresh task"})
    task_id = create.json()["id"]

    response = client.get("/tasks/recent", params={"days": 7})
    assert response.status_code == status.HTTP_200_OK
    ids = [task["id"] for task in response.json()]
    assert task_id in ids
################################################################################################################


################################################################################################################
# Step 4 - Tasks older than the window are excluded
################################################################################################################
def test_recent_excludes_tasks_older_than_window(client: TestClient) -> None:
    old_task = Task(
        title="Old task",
        created_at=datetime.now(timezone.utc) - timedelta(days=30),
    )
    store = app.dependency_overrides[get_store]()
    store.reset([old_task])

    response = client.get("/tasks/recent", params={"days": 7})
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == []
################################################################################################################


################################################################################################################
# Step 5 - Omitting ?days= defaults to seven days
################################################################################################################
def test_recent_defaults_to_seven_days(client: TestClient) -> None:
    create = client.post("/tasks", json={"title": "Default window task"})
    task_id = create.json()["id"]

    default_response = client.get("/tasks/recent")
    explicit_response = client.get("/tasks/recent", params={"days": 7})

    assert default_response.status_code == status.HTTP_200_OK
    assert explicit_response.status_code == status.HTTP_200_OK
    default_ids = [task["id"] for task in default_response.json()]
    explicit_ids = [task["id"] for task in explicit_response.json()]
    assert task_id in default_ids
    assert default_ids == explicit_ids
################################################################################################################


################################################################################################################
# Step 6 - Invalid days values -> HTTP 422
################################################################################################################
def test_recent_rejects_zero_days(client: TestClient) -> None:
    response = client.get("/tasks/recent", params={"days": 0})
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_recent_rejects_negative_days(client: TestClient) -> None:
    response = client.get("/tasks/recent", params={"days": -1})
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_recent_rejects_non_integer_days(client: TestClient) -> None:
    response = client.get("/tasks/recent", params={"days": "abc"})
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
################################################################################################################


################################################################################################################
# Step 7 - Seeded store: wide window returns every task
################################################################################################################
def test_recent_against_seeded_data(seeded_client: TestClient) -> None:
    listing = seeded_client.get("/tasks").json()
    recent = seeded_client.get("/tasks/recent", params={"days": 365}).json()
    assert len(recent) == len(listing)
################################################################################################################
