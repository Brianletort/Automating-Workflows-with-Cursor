################################################################################################################
# app/main.py
# FastAPI entry point for the WorkflowOps Demo App. Mounts the routers,
# seeds the in-memory store on startup, and exposes a simple liveness probe.
# Run locally with:
#     uvicorn app.main:app --reload --port 8000
# Then browse to http://localhost:8000/docs for the auto-generated Swagger UI.
################################################################################################################

################################################################################################################
# Step 1 - Import required libraries
################################################################################################################
from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI

from app.routes import tasks_router
from app.store import get_store
################################################################################################################


################################################################################################################
# Step 2 - Define the lifespan handler
# Runs once at startup and once at shutdown. We use it to seed the in-memory
# store from data/seed_tasks.json so Swagger UI has something to show on
# first load.
################################################################################################################
@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    get_store().seed_from_file()
    yield
################################################################################################################


################################################################################################################
# Step 3 - Create the FastAPI application
# title and version surface in /docs and /openapi.json - useful when the
# Cursor MCP integration looks at the API contract later in the course.
################################################################################################################
app = FastAPI(
    title="WorkflowOps Demo App",
    version="0.1.0",
    description=(
        "Small task-management service used to demonstrate Cursor workflow "
        "automation throughout the course."
    ),
    lifespan=lifespan,
)
################################################################################################################


################################################################################################################
# Step 4 - Wire the routers
################################################################################################################
app.include_router(tasks_router)
################################################################################################################


################################################################################################################
# Step 5 - GET /healthz - liveness probe
# Used by the validate_project.py script in Module 2 to confirm the server
# is up before running its other checks.
################################################################################################################
@app.get("/healthz", tags=["health"])
def healthz() -> dict:
    return {"status": "ok"}
################################################################################################################
