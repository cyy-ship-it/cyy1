"""Learning record model - tracks student learning progress and analytics."""

import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import (
    String, Integer, Float, Boolean, DateTime,
    Enum as SAEnum, ForeignKey, JSON,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.question import Subject
import enum


class LearningAction(str, enum.Enum):
    ANSWERED_QUESTION = "answered_question"
    COMPLETED_EXAM = "completed_exam"
    REVIEWED_MISTAKE = "reviewed_mistake"
    WATCHED_LESSON = "watched_lesson"
    ASKED_AI = "asked_ai"


class LearningRecord(Base):
    """Individual learning event record."""
    __tablename__ = "learning_records"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    student_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id"), index=True
    )
    action: Mapped[LearningAction] = mapped_column(
        SAEnum(LearningAction, name="learning_action", create_constraint=False), index=True
    )
    subject: Mapped[Subject] = mapped_column(
        SAEnum(Subject, name="subject", create_constraint=False), index=True
    )
    knowledge_points: Mapped[Optional[str]] = mapped_column(JSON, default=list, nullable=True)

    # Related entities
    question_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("questions.id"), nullable=True
    )
    exam_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("exams.id"), nullable=True
    )
    submission_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("submissions.id"), nullable=True
    )

    # Performance
    score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    is_correct: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    time_spent_seconds: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # Metadata
    extra_metadata: Mapped[Optional[dict]] = mapped_column("metadata", JSON, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    # Relationships
    student = relationship("User", back_populates="learning_records")

    def __repr__(self) -> str:
        return f"<LearningRecord {self.action.value} - {self.subject.value}>"


class KnowledgeMastery(Base):
    """Tracks student's mastery level for each knowledge point."""
    __tablename__ = "knowledge_mastery"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    student_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id"), index=True
    )
    subject: Mapped[Subject] = mapped_column(
        SAEnum(Subject, name="subject", create_constraint=False), index=True
    )
    knowledge_point: Mapped[str] = mapped_column(String(200), index=True)

    # Mastery metrics
    total_attempts: Mapped[int] = mapped_column(Integer, default=0)
    correct_attempts: Mapped[int] = mapped_column(Integer, default=0)
    correct_rate: Mapped[float] = mapped_column(Float, default=0.0)
    mastery_level: Mapped[float] = mapped_column(Float, default=0.0)  # 0.0 ~ 1.0

    # Recent performance (last 10 attempts)
    recent_results: Mapped[Optional[str]] = mapped_column(JSON, default=list, nullable=True)
    consecutive_correct: Mapped[int] = mapped_column(Integer, default=0)
    consecutive_wrong: Mapped[int] = mapped_column(Integer, default=0)

    # Recommended next action
    needs_review: Mapped[bool] = mapped_column(Boolean, default=False)
    recommended_difficulty: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)

    last_practiced_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    def __repr__(self) -> str:
        return f"<KnowledgeMastery {self.knowledge_point}: {self.mastery_level:.0%}>"
