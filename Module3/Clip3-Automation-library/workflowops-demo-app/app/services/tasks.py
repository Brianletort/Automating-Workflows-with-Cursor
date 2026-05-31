################################################################################################################
# app/services/tasks.py
# Thin business-logic layer between the FastAPI routes and the in-memory
# store. Includes summarize() (added in Module 1, Clip 2) and an optional
# priority filter on list_tasks (added in Module 2, Clip 3).
################################################################################################################

################################################################################################################
# Step 1 - Import required libraries
################################################################################################################
from __future__ import annotations

from collections import Counter
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional
from uuid import UUID

from app.models import Priority, Status, Task, TaskCreate, TaskUpdate
from app.store import MemoryTaskStore
################################################################################################################


################################################################################################################
# Step 2 - Define the TaskService
################################################################################################################
class TaskService:
    def __init__(self, store: MemoryTaskStore) -> None:
        self._store = store

    ############################################################################################################
    # Step 3 - list_tasks(priority=None)
    # When no priority filter is given, returns every task. When a priority
    # is given, returns only tasks at that level. The endpoint hands the
    # query parameter through unchanged so consumers can opt in.
    ############################################################################################################
    def list_tasks(self, priority: Optional[Priority] = None) -> List[Task]:
        tasks = self._store.list()
        if priority is None:
            return tasks
        return [task for task in tasks if task.priority is priority]
    ############################################################################################################

    def get_task(self, task_id: UUID) -> Optional[Task]:
        return self._store.get(task_id)

    def create_task(self, payload: TaskCreate) -> Task:
        return self._store.create(payload)

    def update_task(self, task_id: UUID, payload: TaskUpdate) -> Optional[Task]:
        return self._store.update(task_id, payload)

    def delete_task(self, task_id: UUID) -> bool:
        return self._store.delete(task_id)

    ############################################################################################################
    # Step 4 - summarize()
    # Roll the current set of tasks up into a small report the API surfaces
    # via GET /tasks/summary. Keeping the math here (not in the route) makes
    # the operation testable without touching HTTP and reusable elsewhere.
    ############################################################################################################
    def summarize(self) -> Dict[str, Any]:
        tasks = self._store.list()
        by_priority = Counter(task.priority.value for task in tasks)
        completed = sum(1 for task in tasks if task.status is Status.DONE)
        open_count = sum(1 for task in tasks if task.status is Status.OPEN)
        in_progress = sum(1 for task in tasks if task.status is Status.IN_PROGRESS)
        return {
            "total": len(tasks),
            "completed": completed,
            "open": open_count,
            "in_progress": in_progress,
            "by_priority": {
                Priority.HIGH.value: by_priority.get(Priority.HIGH.value, 0),
                Priority.MEDIUM.value: by_priority.get(Priority.MEDIUM.value, 0),
                Priority.LOW.value: by_priority.get(Priority.LOW.value, 0),
            },
        }
    ############################################################################################################

    ############################################################################################################
    # Step 5 - list_recent_tasks(days=7)
    # Return tasks whose created_at falls within the last N days. The cutoff
    # is inclusive so a task created exactly at the boundary is included.
    ############################################################################################################
    def list_recent_tasks(self, days: int = 7) -> List[Task]:
        cutoff = datetime.now(timezone.utc) - timedelta(days=days)
        return [task for task in self._store.list() if task.created_at >= cutoff]
    ############################################################################################################
################################################################################################################
