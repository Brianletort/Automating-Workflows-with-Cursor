################################################################################################################
# tests/test_tasks_summary.py
# Cover the /tasks/summary endpoint added in Module 1, Clip 2. The endpoint
# answers four questions in a single response: how many tasks total, how many
# are done, how many are still open, and how many sit at each priority.
################################################################################################################

################################################################################################################
# Step 1 - Import required libraries
################################################################################################################
from __future__ import annotations

from fastapi import status
from fastapi.testclient import TestClient
################################################################################################################


################################################################################################################
# Step 2 - Empty store -> all counts are zero
################################################################################################################
def test_summary_is_all_zero_on_empty_store(client: TestClient) -> None:
    response = client.get("/tasks/summary")
    assert response.status_code == status.HTTP_200_OK
    body = response.json()
    assert body["total"] == 0
    assert body["completed"] == 0
    assert body["open"] == 0
    assert body["in_progress"] == 0
    assert body["by_priority"] == {"high": 0, "medium": 0, "low": 0}
################################################################################################################


################################################################################################################
# Step 3 - Counts reflect created tasks
################################################################################################################
def test_summary_counts_created_tasks(client: TestClient) -> None:
    client.post("/tasks", json={"title": "A", "priority": "high", "status": "open"})
    client.post("/tasks", json={"title": "B", "priority": "high", "status": "done"})
    client.post("/tasks", json={"title": "C", "priority": "low", "status": "in_progress"})

    response = client.get("/tasks/summary")
    body = response.json()
    assert body["total"] == 3
    assert body["completed"] == 1
    assert body["open"] == 1
    assert body["in_progress"] == 1
    assert body["by_priority"]["high"] == 2
    assert body["by_priority"]["medium"] == 0
    assert body["by_priority"]["low"] == 1
################################################################################################################


################################################################################################################
# Step 4 - Seeded store: summary still adds up to the row count
################################################################################################################
def test_summary_matches_seed_total(seeded_client: TestClient) -> None:
    listing = seeded_client.get("/tasks").json()
    summary = seeded_client.get("/tasks/summary").json()
    assert summary["total"] == len(listing)
    assert summary["completed"] + summary["open"] + summary["in_progress"] == summary["total"]
    by_priority_total = sum(summary["by_priority"].values())
    assert by_priority_total == summary["total"]
################################################################################################################
