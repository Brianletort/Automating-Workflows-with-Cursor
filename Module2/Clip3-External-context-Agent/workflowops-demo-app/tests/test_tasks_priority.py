################################################################################################################
# tests/test_tasks_priority.py
# Cover the optional ?priority= filter on GET /tasks. Callers can request a
# single priority level without pulling the full list and filtering client-side.
################################################################################################################

################################################################################################################
# Step 1 - Import required libraries
################################################################################################################
from __future__ import annotations

from fastapi import status
from fastapi.testclient import TestClient
################################################################################################################


################################################################################################################
# Step 2 - Helper to seed tasks across priorities
################################################################################################################
def _seed_mixed_priorities(client: TestClient) -> None:
    client.post("/tasks", json={"title": "High task", "priority": "high"})
    client.post("/tasks", json={"title": "Medium task", "priority": "medium"})
    client.post("/tasks", json={"title": "Low task", "priority": "low"})
################################################################################################################


################################################################################################################
# Step 3 - No param returns every task
################################################################################################################
def test_list_tasks_without_priority_returns_all(client: TestClient) -> None:
    _seed_mixed_priorities(client)

    response = client.get("/tasks")
    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == 3
################################################################################################################


################################################################################################################
# Step 4 - Happy path: filter by high
################################################################################################################
def test_list_tasks_priority_high_returns_only_high(client: TestClient) -> None:
    _seed_mixed_priorities(client)

    response = client.get("/tasks", params={"priority": "high"})
    assert response.status_code == status.HTTP_200_OK
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["priority"] == "high"
    assert tasks[0]["title"] == "High task"
################################################################################################################


################################################################################################################
# Step 5 - Happy path: filter by medium
################################################################################################################
def test_list_tasks_priority_medium_returns_only_medium(client: TestClient) -> None:
    _seed_mixed_priorities(client)

    response = client.get("/tasks", params={"priority": "medium"})
    assert response.status_code == status.HTTP_200_OK
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["priority"] == "medium"
    assert tasks[0]["title"] == "Medium task"
################################################################################################################


################################################################################################################
# Step 6 - Happy path: filter by low
################################################################################################################
def test_list_tasks_priority_low_returns_only_low(client: TestClient) -> None:
    _seed_mixed_priorities(client)

    response = client.get("/tasks", params={"priority": "low"})
    assert response.status_code == status.HTTP_200_OK
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["priority"] == "low"
    assert tasks[0]["title"] == "Low task"
################################################################################################################


################################################################################################################
# Step 7 - Empty result when no tasks match the requested priority
################################################################################################################
def test_list_tasks_priority_high_returns_empty_when_none_match(client: TestClient) -> None:
    client.post("/tasks", json={"title": "Only low", "priority": "low"})

    response = client.get("/tasks", params={"priority": "high"})
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == []
################################################################################################################


################################################################################################################
# Step 8 - Invalid priority value returns 422
################################################################################################################
def test_list_tasks_invalid_priority_returns_422(client: TestClient) -> None:
    response = client.get("/tasks", params={"priority": "urgent"})
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
################################################################################################################
