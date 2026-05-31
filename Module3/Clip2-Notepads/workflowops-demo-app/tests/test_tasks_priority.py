################################################################################################################
# tests/test_tasks_priority.py
# Cover the optional ?priority= filter on GET /tasks added in Module 2,
# Clip 3 from the structured issue .issues/PRIORITY-FILTER.md. Validates
# that omitting the filter returns every task, that filtering returns only
# tasks at that level, and that an invalid value is rejected with HTTP 422.
################################################################################################################

################################################################################################################
# Step 1 - Import required libraries
################################################################################################################
from __future__ import annotations

from fastapi import status
from fastapi.testclient import TestClient
################################################################################################################


################################################################################################################
# Step 2 - No filter -> every task
################################################################################################################
def test_list_without_priority_returns_all(client: TestClient) -> None:
    client.post("/tasks", json={"title": "A", "priority": "high"})
    client.post("/tasks", json={"title": "B", "priority": "medium"})
    client.post("/tasks", json={"title": "C", "priority": "low"})
    response = client.get("/tasks")
    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == 3
################################################################################################################


################################################################################################################
# Step 3 - ?priority=high -> only high-priority tasks
################################################################################################################
def test_filter_by_priority_high(client: TestClient) -> None:
    client.post("/tasks", json={"title": "A", "priority": "high"})
    client.post("/tasks", json={"title": "B", "priority": "medium"})
    client.post("/tasks", json={"title": "C", "priority": "high"})
    response = client.get("/tasks", params={"priority": "high"})
    body = response.json()
    assert len(body) == 2
    assert all(t["priority"] == "high" for t in body)
################################################################################################################


################################################################################################################
# Step 4 - ?priority=low -> empty when no low-priority tasks exist
################################################################################################################
def test_filter_by_priority_returns_empty_when_none_match(client: TestClient) -> None:
    client.post("/tasks", json={"title": "A", "priority": "high"})
    response = client.get("/tasks", params={"priority": "low"})
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == []
################################################################################################################


################################################################################################################
# Step 5 - Invalid priority value -> HTTP 422
################################################################################################################
def test_invalid_priority_value_is_rejected(client: TestClient) -> None:
    response = client.get("/tasks", params={"priority": "urgent"})
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
################################################################################################################


################################################################################################################
# Step 6 - Filter works against seeded data
################################################################################################################
def test_filter_against_seeded_data(seeded_client: TestClient) -> None:
    all_tasks = seeded_client.get("/tasks").json()
    high_only = seeded_client.get("/tasks", params={"priority": "high"}).json()
    assert len(high_only) <= len(all_tasks)
    assert all(t["priority"] == "high" for t in high_only)
################################################################################################################
