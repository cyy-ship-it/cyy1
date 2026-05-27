"""Exam/Quiz model - groups questions into exams or practice sessions."""

import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import (
    String, Text, Integer, Float, Boolean, DateTime,
    Enum as SAEnum, ForeignKey, JSON,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.question import Subject, Difficulty
import enum


class ExamType(str, enum.Enum):
    PRACTICE = "practice"       # Free practice
    QUIZ = "quiz"               # Timed quiz
    HOMEWORK = "homework"       # Teacher assigned
    EXAM = "exam"               # Formal exam
    CUSTOM = "custom"           # Custom exam


class ExamStatus(str, enum.Enum):
    DRAFT = "draft"
    PUBLISHED = "published"
    CLOSED = "closed"


class Exam(Base):
    __tablename__ = "exams"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    exam_type: Mapped[ExamType] = mapped_column(
        SAEnum(ExamType, name="exam_type", create_constraint=False), default=ExamType.PRACTICE
    )
    status: Mapped[ExamStatus] = mapped_column(
        SAEnum(ExamStatus, name="exam_status", create_constraint=False), default=ExamStatus.DRAFT
    )

    # Configuration
    subject: Mapped[Subject] = mapped_column(
        SAEnum(Subject, name="subject", create_constraint=False), index=True
    )
    grade: Mapped[str] = mapped_column(String(20), index=True)
    difficulty: Mapped[Difficulty] = mapped_column(
        SAEnum(Difficulty, name="difficulty", create_constraint=False)
    )
    total_score: Mapped[float] = mapped_column(Float, default=100.0)
    time_limit_minutes: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)  # Null = no limit
    question_count: Mapped[int] = mapped_column(Integer, default=0)

    # Who created this exam
    created_by: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("users.id"), nullable=True
    )
    assigned_to: Mapped[Optional[str]] = mapped_column(
        JSON, default=list
    )  # List of student IDs (for homework), stored as JSON array

    # AI generation metadata
    is_ai_generated: Mapped[bool] = mapped_column(Boolean, default=False)
    generation_prompt: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)  # Parameters used for AI generation

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
    published_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    closed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    questions = relationship("ExamQuestion", back_populates="exam", lazy="selectin",
                             cascade="all, delete-orphan")
    submissions = relationship("Submission", back_populates="exam", lazy="selectin")

    def __repr__(self) -> str:
        return f"<Exam {self.title} ({self.exam_type.value})>"


class ExamQuestion(Base):
    """Junction table linking exams to questions with ordering."""
    __tablename__ = "exam_questions"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    exam_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("exams.id", ondelete="CASCADE"), index=True
    )
    question_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("questions.id"), index=True
    )
    order: Mapped[int] = mapped_column(Integer, default=0)
    score: Mapped[float] = mapped_column(Float, default=1.0)

    # Relationships
    exam = relationship("Exam", back_populates="questions")
    question = relationship("Question")
