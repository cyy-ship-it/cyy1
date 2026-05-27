"""Analytics schemas for learning data visualization."""

from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, Field


class KnowledgePointMastery(BaseModel):
    knowledge_point: str
    total_attempts: int
    correct_attempts: int
    correct_rate: float
    mastery_level: float
    needs_review: bool


class SubjectAnalytics(BaseModel):
    subject: str
    total_questions_answered: int
    correct_count: int
    correct_rate: float
    average_score: float
    total_time_spent_minutes: float
    knowledge_points: List[KnowledgePointMastery]


class StudentAnalyticsResponse(BaseModel):
    student_id: str
    overall_correct_rate: float
    total_questions_answered: int
    total_time_spent_minutes: float
    streak_days: int
    subjects: List[SubjectAnalytics]
    weak_points: List[KnowledgePointMastery]  # Mastery < 0.6
    strong_points: List[KnowledgePointMastery]  # Mastery >= 0.8


class LearningTrendPoint(BaseModel):
    date: str
    questions_answered: int
    correct_rate: float
    time_spent_minutes: float


class LearningTrendResponse(BaseModel):
    student_id: str
    subject: Optional[str] = None
    period: str  # "week", "month", "year"
    data: List[LearningTrendPoint]
