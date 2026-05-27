"""Tests for core services."""

import pytest
from app.core.security import verify_password, get_password_hash, create_access_token, decode_access_token
from app.services.ai_service import _parse_json_response


class TestSecurity:
    """Tests for security utilities."""

    def test_password_hashing(self):
        """Test password hash and verify."""
        password = "test_password_123"
        hashed = get_password_hash(password)
        assert hashed != password
        assert verify_password(password, hashed)
        assert not verify_password("wrong_password", hashed)

    def test_jwt_token(self):
        """Test JWT token creation and decoding."""
        data = {"sub": "test-user-id", "role": "student"}
        token = create_access_token(data)
        assert token is not None

        decoded = decode_access_token(token)
        assert decoded is not None
        assert decoded["sub"] == "test-user-id"
        assert decoded["role"] == "student"

    def test_invalid_token(self):
        """Test invalid token handling."""
        result = decode_access_token("invalid_token_here")
        assert result is None


class TestAIService:
    """Tests for AI service utilities."""

    def test_parse_json_response_valid(self):
        """Test parsing valid JSON from LLM response."""
        response = '{"score": 85, "feedback": "Good job!"}'
        result = _parse_json_response(response)
        assert result is not None
        assert result["score"] == 85
        assert result["feedback"] == "Good job!"

    def test_parse_json_response_with_code_block(self):
        """Test parsing JSON from markdown code block."""
        response = '```json\n{"score": 90, "feedback": "Excellent!"}\n```'
        result = _parse_json_response(response)
        assert result is not None
        assert result["score"] == 90

    def test_parse_json_response_invalid(self):
        """Test parsing invalid JSON."""
        response = "This is not JSON at all"
        result = _parse_json_response(response)
        assert result is None

    def test_parse_json_response_array(self):
        """Test parsing JSON array."""
        response = '[{"id": 1, "name": "Q1"}, {"id": 2, "name": "Q2"}]'
        result = _parse_json_response(response)
        assert result is not None
        assert len(result) == 2
        assert result[0]["id"] == 1
