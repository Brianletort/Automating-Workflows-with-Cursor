################################################################################################################
# tests/test_tasks_api.py
# Black-box tests against the public /tasks API. Each test starts from an
# empty store via the client fixture in conftest.py and exercises a single
# slice of behavior.
################################################################################################################

################################################################################################################
# Step 1 - Import required libraries
################################################################################################################
from __future__ import annotations

from fastapi import status
from fastapi.testclient import TestClient
################################################################################################################


################################################################################################################
# Step 2 - Health probe sanity check
################################################################################################################
def test_healthz_returns_ok(client: TestClient) -> None:
    response = client.get("/healthz")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"status": "ok"}
################################################################################################################


################################################################################################################
# Step 3 - Listing tasks on an empty store returns an empty list
################################################################################################################
def test_list_tasks_returns_empty_initially(client: TestClient) -> None:
    response = client.get("/tasks")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == []
################################################################################################################


################################################################################################################
# Step 4 - Creating a task echoes the persisted record
################################################################################################################
def test_create_task_echoes_record(client: TestClient) -> None:
    payload = {
        "title": "Write the demo script",
        "description": "Module 1, clip 2.",
        "priority": "high",
        "status": "open",
    }
    response = client.post("/tasks", json=payload)
    assert response.status_code == status.HTTP_201_CREATED
    body = response.json()
    assert body["title"] == payload["title"]
    assert body["priority"] == "high"
    assert body["status"] == "open"
    assert "id" in body
    assert "created_at" in body
################################################################################################################


################################################################################################################
# Step 5 - Round-trip: create then fetch by id
################################################################################################################
def test_get_task_round_trip(client: TestClient) -> None:
    create = client.post("/tasks", json={"title": "Round trip"})
    task_id = create.json()["id"]
    fetch = client.get(f"/tasks/{task_id}")
    assert fetch.status_code == status.HTTP_200_OK
    assert fetch.json()["id"] == task_id
################################################################################################################


################################################################################################################
# Step 6 - PATCH updates only the fields we send
################################################################################################################
def test_patch_task_updates_only_provided_fields(client: TestClient) -> None:
    create = client.post(
        "/tasks",
        json={"title": "Start", "priority": "low", "status": "open"},
    )
    task_id = create.json()["id"]
    patch = client.patch(f"/tasks/{task_id}", json={"status": "done"})
    assert patch.status_code == status.HTTP_200_OK
    body = patch.json()
    assert body["status"] == "done"
    # priority and title untouched
    assert body["priority"] == "low"
    assert body["title"] == "Start"
################################################################################################################


################################################################################################################
# Step 7 - DELETE returns 204 and the task disappears
################################################################################################################
def test_delete_task_removes_it(client: TestClient) -> None:
    create = client.post("/tasks", json={"title": "Delete me"})
    task_id = create.json()["id"]
    deleted = client.delete(f"/tasks/{task_id}")
    assert deleted.status_code == status.HTTP_204_NO_CONTENT
    missing = client.get(f"/tasks/{task_id}")
    assert missing.status_code == status.HTTP_404_NOT_FOUND
################################################################################################################


################################################################################################################
# Step 8 - GET on an unknown id returns 404
################################################################################################################
def test_get_unknown_task_returns_404(client: TestClient) -> None:
    response = client.get("/tasks/00000000-0000-4000-8000-000000000000")
    assert response.status_code == status.HTTP_404_NOT_FOUND
################################################################################################################


################################################################################################################
# Step 9 - Seeded fixture loads the standard sample data
################################################################################################################
def test_seed_fixture_loads_sample_data(seeded_client: TestClient) -> None:
    response = seeded_client.get("/tasks")
    assert response.status_code == status.HTTP_200_OK
    tasks = response.json()
    assert len(tasks) >= 10
################################################################################################################
