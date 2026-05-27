"""Submission schemas for request/response validation."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class SubmissionCreate(BaseModel):
    question_id: str
    student_answer: str
    exam_id: Optional[str] = None
    time_spent_seconds: Optional[int] = None


class SubmissionResponse(BaseModel):
    id: str
    student_id: str
    question_id: str
    exam_id: Optional[str] = None
    student_answer: str
    status: str
    score: Optional[float] = None
    max_score: float
    is_correct: Optional[bool] = None
    feedback: Optional[str] = None
    grading_details: Optional[dict] = None
    submitted_at: datetime
    graded_at: Optional[datetime] = None
    time_spent_seconds: Optional[int] = None

    class Config:
        from_attributes = True


class GradingResult(BaseModel):
    submission_id: str
    score: float
    max_score: float
    is_correct: bool
    feedback: str
    grading_details: Optional[dict] = None
