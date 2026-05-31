################################################################################################################
# app/models/task.py
# Pydantic models for the Task entity: Task, TaskCreate, TaskUpdate, and the
# Priority and Status enums. These are the shapes the API speaks in JSON,
# and the shapes the in-memory store keeps around.
################################################################################################################

################################################################################################################
# Step 1 - Import required libraries
################################################################################################################
from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field
################################################################################################################


################################################################################################################
# Step 2 - Define the Priority enum
# Three levels keeps the API obvious without exploding the test surface.
################################################################################################################
class Priority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
################################################################################################################


################################################################################################################
# Step 3 - Define the Status enum
# Tasks always start in OPEN and move forward through IN_PROGRESS to DONE.
################################################################################################################
class Status(str, Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    DONE = "done"
################################################################################################################


################################################################################################################
# Step 4 - Define the canonical Task model
# This is what the API returns and what the store keeps. Every field is
# explicit so the OpenAPI schema (which Swagger reads at /docs) stays clean.
################################################################################################################
class Task(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    title: str
    description: Optional[str] = None
    priority: Priority = Priority.MEDIUM
    status: Status = Status.OPEN
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
################################################################################################################


################################################################################################################
# Step 5 - Define the TaskCreate input model
# What a client must send to POST /tasks. ID and timestamps are server-assigned.
################################################################################################################
class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    priority: Priority = Priority.MEDIUM
    status: Status = Status.OPEN
################################################################################################################


################################################################################################################
# Step 6 - Define the TaskUpdate input model
# All fields are optional so PATCH only updates what the caller provided.
################################################################################################################
class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[Priority] = None
    status: Optional[Status] = None
################################################################################################################
