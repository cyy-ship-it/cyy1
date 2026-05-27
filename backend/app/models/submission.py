"""Submission model - records student answers and grading results."""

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


class SubmissionStatus(str, enum.Enum):
    PENDING = "pending"        # Waiting for grading
    GRADED = "graded"          # Graded (auto or manual)
    REVIEWING = "reviewing"    # Under manual review


class Submission(Base):
    __tablename__ = "submissions"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    student_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id"), index=True
    )
    question_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("questions.id"), index=True
    )
    exam_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("exams.id"), nullable=True, index=True
    )

    # Student's answer
    student_answer: Mapped[str] = mapped_column(Text)

    # Grading results
    status: Mapped[SubmissionStatus] = mapped_column(
        SAEnum(SubmissionStatus, name="submission_status", create_constraint=False),
        default=SubmissionStatus.PENDING
    )
    score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    max_score: Mapped[float] = mapped_column(Float, default=1.0)
    is_correct: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    feedback: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # AI or teacher feedback
    grading_details: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)  # Detailed grading breakdown

    # Time tracking
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    submitted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    graded_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    time_spent_seconds: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # Grading method
    graded_by_ai: Mapped[bool] = mapped_column(Boolean, default=False)
    graded_by_teacher_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("users.id"), nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    # Relationships
    student = relationship("User", back_populates="submissions", foreign_keys=[student_id])
    question = relationship("Question", back_populates="submissions")
    exam = relationship("Exam", back_populates="submissions")

    def __repr__(self) -> str:
        return f"<Submission {self.id} - {'Correct' if self.is_correct else 'Incorrect' if self.is_correct is False else 'Pending'}>"
