################################################################################################################
# app/store/memory.py
# In-memory task store. The whole point is to keep persistence boring so the
# demos can focus on Cursor's workflow automation. Backed by a dict keyed
# on Task.id and seeded once at app start-up from data/seed_tasks.json.
################################################################################################################

################################################################################################################
# Step 1 - Import required libraries
################################################################################################################
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Iterable, List, Optional
from uuid import UUID

from app.models import Task, TaskCreate, TaskUpdate
################################################################################################################


################################################################################################################
# Step 2 - Locate the seed-data file
# The seed file lives at the project root under data/ . We resolve it
# relative to this module so the app runs no matter where uvicorn is started.
################################################################################################################
SEED_PATH = Path(__file__).resolve().parents[2] / "data" / "seed_tasks.json"
################################################################################################################


################################################################################################################
# Step 3 - Define the MemoryTaskStore
# One instance is shared across the request lifecycle via the get_store
# FastAPI dependency below. Methods are intentionally synchronous because
# nothing here is doing I/O against a real database.
################################################################################################################
class MemoryTaskStore:
    def __init__(self) -> None:
        self._tasks: Dict[UUID, Task] = {}

    def seed_from_file(self, path: Path = SEED_PATH) -> None:
        """Load tasks from a JSON file. Idempotent: clears state first."""
        self._tasks.clear()
        if not path.exists():
            return
        with path.open("r", encoding="utf-8") as fh:
            raw = json.load(fh)
        for entry in raw:
            task = Task.model_validate(entry)
            self._tasks[task.id] = task

    def list(self) -> List[Task]:
        return list(self._tasks.values())

    def get(self, task_id: UUID) -> Optional[Task]:
        return self._tasks.get(task_id)

    def create(self, payload: TaskCreate) -> Task:
        task = Task(**payload.model_dump())
        self._tasks[task.id] = task
        return task

    def update(self, task_id: UUID, payload: TaskUpdate) -> Optional[Task]:
        existing = self._tasks.get(task_id)
        if existing is None:
            return None
        updates = payload.model_dump(exclude_unset=True)
        updated = existing.model_copy(update=updates)
        self._tasks[task_id] = updated
        return updated

    def delete(self, task_id: UUID) -> bool:
        return self._tasks.pop(task_id, None) is not None

    def reset(self, tasks: Optional[Iterable[Task]] = None) -> None:
        """Used by tests to drop all state and optionally re-seed."""
        self._tasks.clear()
        if tasks is not None:
            for task in tasks:
                self._tasks[task.id] = task
################################################################################################################


################################################################################################################
# Step 4 - Module-level singleton and dependency provider
# FastAPI dependencies are functions, so we expose get_store() to return the
# singleton. Tests override this dependency to swap in a fresh store.
################################################################################################################
_store: MemoryTaskStore = MemoryTaskStore()


def get_store() -> MemoryTaskStore:
    return _store
################################################################################################################
