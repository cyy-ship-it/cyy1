"""Question and related models."""

import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import (
    String, Text, Integer, Float, Boolean, DateTime,
    Enum as SAEnum, ForeignKey, JSON,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
import enum


class Subject(str, enum.Enum):
    MATH = "math"
    CHINESE = "chinese"
    ENGLISH = "english"
    PHYSICS = "physics"
    CHEMISTRY = "chemistry"
    BIOLOGY = "biology"
    HISTORY = "history"
    GEOGRAPHY = "geography"
    POLITICS = "politics"


class Difficulty(str, enum.Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"
    COMPETITION = "competition"


class QuestionType(str, enum.Enum):
    SINGLE_CHOICE = "single_choice"
    MULTIPLE_CHOICE = "multiple_choice"
    FILL_BLANK = "fill_blank"
    TRUE_FALSE = "true_false"
    SHORT_ANSWER = "short_answer"
    ESSAY = "essay"


class Question(Base):
    __tablename__ = "questions"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    subject: Mapped[Subject] = mapped_column(
        SAEnum(Subject, name="subject", create_constraint=False), index=True
    )
    question_type: Mapped[QuestionType] = mapped_column(
        SAEnum(QuestionType, name="question_type", create_constraint=False), index=True
    )
    difficulty: Mapped[Difficulty] = mapped_column(
        SAEnum(Difficulty, name="difficulty", create_constraint=False), index=True
    )
    grade: Mapped[str] = mapped_column(String(20), index=True)  # e.g., "grade_7", "grade_10"
    chapter: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    knowledge_points: Mapped[Optional[str]] = mapped_column(JSON, default=list)  # Stored as JSON array
    tags: Mapped[Optional[str]] = mapped_column(JSON, default=list)  # Stored as JSON array

    # Content
    content: Mapped[str] = mapped_column(Text)  # Question text (markdown supported)
    options: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)  # For choice questions: {"A": "...", "B": "..."}
    answer: Mapped[str] = mapped_column(Text)  # Correct answer
    explanation: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # Detailed explanation
    hint: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # Hint for students
    score: Mapped[float] = mapped_column(Float, default=1.0)  # Default score

    # Metadata
    is_ai_generated: Mapped[bool] = mapped_column(Boolean, default=False)
    is_public: Mapped[bool] = mapped_column(Boolean, default=True)
    source: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)  # e.g., "teacher_created", "ai_generated"
    created_by: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("users.id"), nullable=True
    )
    usage_count: Mapped[int] = mapped_column(Integer, default=0)
    correct_rate: Mapped[Optional[float]] = mapped_column(Float, default=None, nullable=True)  # Historical correct rate

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # Relationships
    submissions = relationship("Submission", back_populates="question", lazy="selectin")

    def __repr__(self) -> str:
        return f"<Question {self.subject.value} [{self.difficulty.value}]>"
