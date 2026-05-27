"""Exam schemas for request/response validation."""

from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, Field

from app.models.question import Subject, Difficulty
from app.models.exam import ExamType, ExamStatus


class ExamCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    exam_type: ExamType = ExamType.PRACTICE
    subject: Subject
    grade: str
    difficulty: Difficulty
    total_score: float = 100.0
    time_limit_minutes: Optional[int] = None
    question_ids: List[str] = Field(default_factory=list)


class ExamUpdate(BaseModel):
    """Schema for updating an exam."""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    exam_type: Optional[ExamType] = None
    subject: Optional[Subject] = None
    grade: Optional[str] = None
    difficulty: Optional[Difficulty] = None
    total_score: Optional[float] = None
    time_limit_minutes: Optional[int] = None
    question_ids: Optional[List[str]] = None


class ExamGenerateRequest(BaseModel):
    """Request schema for AI exam generation."""
    title: str = Field(..., min_length=1, max_length=200)
    exam_type: ExamType = ExamType.PRACTICE
    subject: Subject
    grade: str
    difficulty: Difficulty
    question_count: int = Field(default=10, ge=1, le=50)
    total_score: float = 100.0
    time_limit_minutes: Optional[int] = None
    chapters: Optional[List[str]] = None
    knowledge_points: Optional[List[str]] = None
    include_explanation: bool = True


class ExamResponse(BaseModel):
    id: str
    title: str
    description: Optional[str] = None
    exam_type: ExamType
    status: ExamStatus
    subject: Subject
    grade: str
    difficulty: Difficulty
    total_score: float
    time_limit_minutes: Optional[int] = None
    question_count: int
    is_ai_generated: bool
    created_by: Optional[str] = None
    created_at: datetime
    published_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ExamDetailResponse(ExamResponse):
    questions: List[dict] = []  # Will contain question details


class ExamSubmitRequest(BaseModel):
    exam_id: str
    answers: List[dict] = Field(..., description="List of {question_id: str, answer: str}")
    time_spent_seconds: Optional[int] = None
