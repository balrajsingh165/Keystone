"""Shared pytest fixtures: every test starts from fresh synthetic seed data."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.core.db import reset_connection
from app.main import app


@pytest.fixture(autouse=True)
def fresh_db() -> Iterator[None]:
    """Reset the in-memory database before and after each test."""
    reset_connection()
    yield
    reset_connection()


@pytest.fixture
def client() -> TestClient:
    """HTTP client for the FastAPI app; makes no network calls."""
    return TestClient(app)
