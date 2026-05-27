"""Pytest fixtures for testing."""

import pytest
from typing import AsyncGenerator
from httpx import AsyncClient, ASGITransport

from app.main import app
from app.core.database import get_db, async_session_factory, engine, Base


@pytest.fixture
def test_app():
    """Return the FastAPI application."""
    return app


@pytest.fixture
async def async_client(test_app) -> AsyncGenerator:
    """Create an async HTTP client for testing."""
    transport = ASGITransport(app=test_app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


@pytest.fixture
async def db_session():
    """Create a test database session."""
    async with async_session_factory() as session:
        try:
            yield session
        finally:
            await session.close()
