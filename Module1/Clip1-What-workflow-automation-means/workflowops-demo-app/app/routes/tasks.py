################################################################################################################
# app/routes/tasks.py
# Public HTTP surface for the Task entity. The routes are deliberately
# small - all the work happens in app/services/tasks.py. That separation
# is the same one Cursor will respect when it scopes edits during the demos.
################################################################################################################

################################################################################################################
# Step 1 - Import required libraries
################################################################################################################
from __future__ import annotations

from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.models import Task, TaskCreate, TaskUpdate
from app.services import TaskService
from app.store import MemoryTaskStore, get_store
################################################################################################################


################################################################################################################
# Step 2 - Build a TaskService for each request
# FastAPI calls get_store() once per request. We wrap it in a small factory
# so the service instance is per-request too, which makes future swaps to a
# real database trivial.
################################################################################################################
def get_task_service(store: MemoryTaskStore = Depends(get_store)) -> TaskService:
    return TaskService(store)
################################################################################################################


################################################################################################################
# Step 3 - Define the router
# Prefix is /tasks. The tag is what Swagger UI uses for grouping.
################################################################################################################
router = APIRouter(prefix="/tasks", tags=["tasks"])
################################################################################################################


################################################################################################################
# Step 4 - GET /tasks - list every task
################################################################################################################
@router.get("", response_model=List[Task])
def list_tasks(service: TaskService = Depends(get_task_service)) -> List[Task]:
    return service.list_tasks()
################################################################################################################


################################################################################################################
# Step 5 - GET /tasks/{task_id} - fetch a single task by id
################################################################################################################
@router.get("/{task_id}", response_model=Task)
def get_task(task_id: UUID, service: TaskService = Depends(get_task_service)) -> Task:
    task = service.get_task(task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="task not found")
    return task
################################################################################################################


################################################################################################################
# Step 6 - POST /tasks - create a new task
# Returns 201 on success and echoes the created task so clients can grab the id.
################################################################################################################
@router.post("", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate, service: TaskService = Depends(get_task_service)) -> Task:
    return service.create_task(payload)
################################################################################################################


################################################################################################################
# Step 7 - PATCH /tasks/{task_id} - partial update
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
# Step 8 - DELETE /tasks/{task_id} - remove a task
# Returns 204 on success, 404 if the task did not exist.
################################################################################################################
@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
def delete_task(task_id: UUID, service: TaskService = Depends(get_task_service)) -> Response:
    if not service.delete_task(task_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="task not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
################################################################################################################
