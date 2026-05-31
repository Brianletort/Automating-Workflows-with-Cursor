################################################################################################################
# app/routes/tasks.py
# Public HTTP surface for the Task entity. /tasks/summary was added in
# Module 1, Clip 2; ?priority= filter was added in Module 2, Clip 3.
################################################################################################################

################################################################################################################
# Step 1 - Import required libraries
################################################################################################################
from __future__ import annotations

from typing import Any, Dict, List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.models import Priority, Status, Task, TaskCreate, TaskUpdate
from app.services import TaskService
from app.store import MemoryTaskStore, get_store
################################################################################################################


################################################################################################################
# Step 2 - Build a TaskService for each request
################################################################################################################
def get_task_service(store: MemoryTaskStore = Depends(get_store)) -> TaskService:
    return TaskService(store)
################################################################################################################


################################################################################################################
# Step 3 - Define the router
################################################################################################################
router = APIRouter(prefix="/tasks", tags=["tasks"])
################################################################################################################


################################################################################################################
# Step 4 - GET /tasks/summary
# Defined BEFORE the /{task_id} route so FastAPI matches the literal path
# first instead of trying to parse "summary" as a UUID.
################################################################################################################
@router.get("/summary")
def summarize_tasks(service: TaskService = Depends(get_task_service)) -> Dict[str, Any]:
    return service.summarize()
################################################################################################################


################################################################################################################
# Step 5 - GET /tasks - list every task, with optional ?priority= filter
# The filter is opt-in: callers who do not pass ?priority= get every task.
################################################################################################################
@router.get("", response_model=List[Task])
def list_tasks(
    priority: Optional[Priority] = None,
    service: TaskService = Depends(get_task_service),
) -> List[Task]:
    return service.list_tasks(priority=priority)
################################################################################################################


################################################################################################################
# Step 6 - GET /tasks/{task_id} - fetch a single task by id
################################################################################################################
@router.get("/{task_id}", response_model=Task)
def get_task(task_id: UUID, service: TaskService = Depends(get_task_service)) -> Task:
    task = service.get_task(task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="task not found")
    return task
################################################################################################################


################################################################################################################
# Step 7 - POST /tasks - create a new task
################################################################################################################
@router.post("", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate, service: TaskService = Depends(get_task_service)) -> Task:
    return service.create_task(payload)
################################################################################################################


################################################################################################################
# Step 8 - PATCH /tasks/{task_id} - partial update
################################################################################################################
@router.patch("/{task_id}", response_model=Task)
def update_task(
    task_id: UUID,
    payload: TaskUpdate,
    service: TaskService = Depends(get_task_service),
) -> Task:
    updated = service.update_task(task_id, payload)
    if updated is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="task not found")
    return updated
################################################################################################################


################################################################################################################
# Step 9 - DELETE /tasks?status= - bulk-clear every task at the given status
# Defined on the collection path ("") with a required query parameter so it
# does not collide with DELETE /tasks/{task_id} on the item path.
################################################################################################################
@router.delete("")
def bulk_delete_tasks(
    status: Status,
    service: TaskService = Depends(get_task_service),
) -> Dict[str, int]:
    deleted = service.delete_by_status(status)
    return {"deleted": deleted}
################################################################################################################


################################################################################################################
# Step 10 - DELETE /tasks/{task_id} - remove a task
################################################################################################################
@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
def delete_task(task_id: UUID, service: TaskService = Depends(get_task_service)) -> Response:
    if not service.delete_task(task_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="task not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
################################################################################################################
