################################################################################################################
# tests/conftest.py
# Shared pytest fixtures. The client fixture wires a fresh in-memory store
# into the app before each test so no test can leak data into another.
################################################################################################################

################################################################################################################
# Step 1 - Import required libraries
################################################################################################################
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.store import MemoryTaskStore, get_store
################################################################################################################


################################################################################################################
# Step 2 - Define a per-test fixture that returns a clean TestClient
# We override the get_store dependency with a fresh MemoryTaskStore so each
# test starts from an empty store. The original store is restored on teardown.
################################################################################################################
@pytest.fixture
def client() -> TestClient:
    fresh_store = MemoryTaskStore()
    app.dependency_overrides[get_store] = lambda: fresh_store
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.pop(get_store, None)
################################################################################################################


################################################################################################################
# Step 3 - Define a fixture that returns a seeded TestClient
# Some tests want the standard seed data loaded. This fixture reuses client
# and asks the store to load the seed file the same way the running app does.
################################################################################################################
@pytest.fixture
def seeded_client(client: TestClient) -> TestClient:
    # Resolve the bound store and ask it to seed itself.
    seeded_store = app.dependency_overrides[get_store]()
    seeded_store.seed_from_file()
    # Replace the override so subsequent requests see the seeded data.
    app.dependency_overrides[get_store] = lambda: seeded_store
    return client
################################################################################################################
