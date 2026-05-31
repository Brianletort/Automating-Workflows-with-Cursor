################################################################################################################
# app/services/tasks.py
# Thin business-logic layer between the FastAPI routes and the in-memory
# store. Keeping logic here (not in routes) is what makes the app feel
# "real" - the same operations would compose against a SQL store without
# touching the HTTP layer.
################################################################################################################

################################################################################################################
# Step 1 - Import required libraries
################################################################################################################
from __future__ import annotations

from typing import List, Optional
from uuid import UUID

from app.models import Task, TaskCreate, TaskUpdate
from app.store import MemoryTaskStore
################################################################################################################


################################################################################################################
# Step 2 - Define the TaskService
# Each method either returns a value or returns None when the requested
# task does not exist. Routes turn None into HTTP 404 responses.
################################################################################################################
class TaskService:
    def __init__(self, store: MemoryTaskStore) -> None:
        self._store = store

    def list_tasks(self) -> List[Task]:
        return self._store.list()

    def get_task(self, task_id: UUID) -> Optional[Task]:
        return self._store.get(task_id)

    def create_task(self, payload: TaskCreate) -> Task:
        return self._store.create(payload)

    def update_task(self, task_id: UUID, payload: TaskUpdate) -> Optional[Task]:
        return self._store.update(task_id, payload)

    def delete_task(self, task_id: UUID) -> bool:
        return self._store.delete(task_id)
################################################################################################################
