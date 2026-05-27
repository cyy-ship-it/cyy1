"""Question schemas for request/response validation."""

from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, Field

from app.models.question import Subject, Difficulty, QuestionType


class QuestionCreate(BaseModel):
    subject: Subject
    question_type: QuestionType
    difficulty: Difficulty
    grade: str
    chapter: Optional[str] = None
    knowledge_points: Optional[List[str]] = None
    tags: Optional[List[str]] = None
    content: str
    options: Optional[dict] = None
    answer: str
    explanation: Optional[str] = None
    hint: Optional[str] = None
    score: float = 1.0


class QuestionUpdate(BaseModel):
    subject: Optional[Subject] = None
    difficulty: Optional[Difficulty] = None
    grade: Optional[str] = None
    chapter: Optional[str] = None
    knowledge_points: Optional[List[str]] = None
    tags: Optional[List[str]] = None
    content: Optional[str] = None
    options: Optional[dict] = None
    answer: Optional[str] = None
    explanation: Optional[str] = None
    hint: Optional[str] = None
    score: Optional[float] = None
    is_public: Optional[bool] = None


class QuestionResponse(BaseModel):
    id: str
    subject: Subject
    question_type: QuestionType
    difficulty: Difficulty
    grade: str
    chapter: Optional[str] = None
    knowledge_points: Optional[List[str]] = None
    tags: Optional[List[str]] = None
    content: str
    options: Optional[dict] = None
    answer: Optional[str] = None  # Only shown to teachers/admins
    explanation: Optional[str] = None
    hint: Optional[str] = None
    score: float
    is_ai_generated: bool
    is_public: bool
    usage_count: int
    correct_rate: Optional[float] = None
    created_at: datetime

    class Config:
        from_attributes = True


class QuestionGenerateRequest(BaseModel):
    """Request schema for AI question generation."""
    subject: Subject
    grade: str
    difficulty: Difficulty
    question_type: Optional[QuestionType] = None
    chapter: Optional[str] = None
    knowledge_points: Optional[List[str]] = None
    count: int = Field(default=5, ge=1, le=20)
    include_explanation: bool = True


class QuestionSearchParams(BaseModel):
    subject: Optional[Subject] = None
    grade: Optional[str] = None
    difficulty: Optional[Difficulty] = None
    question_type: Optional[QuestionType] = None
    chapter: Optional[str] = None
    knowledge_points: Optional[List[str]] = None
    tags: Optional[List[str]] = None
    is_public: Optional[bool] = None
    is_ai_generated: Optional[bool] = None
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)
