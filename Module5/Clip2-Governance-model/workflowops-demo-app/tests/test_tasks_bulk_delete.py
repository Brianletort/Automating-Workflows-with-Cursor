################################################################################################################
# tests/test_tasks_bulk_delete.py
# Cover DELETE /tasks?status= bulk-clear added in Module 5, Clip 2. Validates
# that matching tasks are removed in one call, zero matches return deleted=0,
# and invalid status values are rejected with HTTP 422.
################################################################################################################

################################################################################################################
# Step 1 - Import required libraries
################################################################################################################
from __future__ import annotations

from fastapi import status
from fastapi.testclient import TestClient
################################################################################################################


################################################################################################################
# Step 2 - Bulk delete removes every task at the given status
################################################################################################################
def test_bulk_delete_removes_tasks_at_status(client: TestClient) -> None:
    client.post("/tasks", json={"title": "Open", "status": "open"})
    client.post("/tasks", json={"title": "Done A", "status": "done"})
    client.post("/tasks", json={"title": "In progress", "status": "in_progress"})
    client.post("/tasks", json={"title": "Done B", "status": "done"})

    response = client.delete("/tasks", params={"status": "done"})
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"deleted": 2}

    remaining = client.get("/tasks").json()
    assert len(remaining) == 2
    assert all(task["status"] != "done" for task in remaining)
################################################################################################################


################################################################################################################
# Step 3 - No matching tasks -> deleted count is zero
################################################################################################################
def test_bulk_delete_returns_zero_when_none_match(client: TestClient) -> None:
    client.post("/tasks", json={"title": "Open only", "status": "open"})

    response = client.delete("/tasks", params={"status": "done"})
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"deleted": 0}

    listing = client.get("/tasks").json()
    assert len(listing) == 1
################################################################################################################


################################################################################################################
# Step 4 - Invalid status value -> HTTP 422
################################################################################################################
def test_invalid_status_value_is_rejected(client: TestClient) -> None:
    response = client.delete("/tasks", params={"status": "invalid"})
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
################################################################################################################
