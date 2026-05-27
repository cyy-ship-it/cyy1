"""Tests for questions API."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_search_questions_unauthorized(async_client: AsyncClient):
    """Test question search without auth."""
    response = await async_client.get("/api/questions")
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_create_question_unauthorized(async_client: AsyncClient):
    """Test creating question without auth."""
    response = await async_client.post(
        "/api/questions",
        json={
            "subject": "math",
            "question_type": "single_choice",
            "difficulty": "easy",
            "grade": "grade_7",
            "content": "What is 2+2?",
            "options": {"A": "3", "B": "4", "C": "5", "D": "6"},
            "answer": "B",
        },
    )
    assert response.status_code == 403
