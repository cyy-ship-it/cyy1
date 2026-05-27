"""Initial database schema

Revision ID: 001
Revises:
Create Date: 2026-05-25
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create users table
    op.create_table(
        "users",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("username", sa.String(50), unique=True, index=True, nullable=False),
        sa.Column("email", sa.String(255), unique=True, index=True, nullable=False),
        sa.Column("hashed_password", sa.String(255), nullable=False),
        sa.Column("role", sa.String(20), nullable=False, server_default="student"),
        sa.Column("grade", sa.String(20), nullable=True),
        sa.Column("nickname", sa.String(100), nullable=True),
        sa.Column("avatar_url", sa.String(500), nullable=True),
        sa.Column("is_active", sa.Boolean(), default=True),
        sa.Column("is_verified", sa.Boolean(), default=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    # Create questions table
    op.create_table(
        "questions",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("subject", sa.String(50), nullable=False, index=True),
        sa.Column("question_type", sa.String(50), nullable=False, index=True),
        sa.Column("difficulty", sa.String(20), nullable=False, index=True),
        sa.Column("grade", sa.String(20), nullable=False, index=True),
        sa.Column("chapter", sa.String(100), nullable=True),
        sa.Column("knowledge_points", sa.JSON, default=list),
        sa.Column("tags", sa.JSON, default=list),
        sa.Column("content", sa.Text, nullable=False),
        sa.Column("options", sa.JSON, nullable=True),
        sa.Column("answer", sa.Text, nullable=False),
        sa.Column("explanation", sa.Text, nullable=True),
        sa.Column("hint", sa.Text, nullable=True),
        sa.Column("score", sa.Float, default=1.0),
        sa.Column("is_ai_generated", sa.Boolean, default=False),
        sa.Column("is_public", sa.Boolean, default=True),
        sa.Column("source", sa.String(200), nullable=True),
        sa.Column("created_by", sa.String(36), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("usage_count", sa.Integer, default=0),
        sa.Column("correct_rate", sa.Float, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    # Create exams table
    op.create_table(
        "exams",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("description", sa.Text, nullable=True),
        sa.Column("exam_type", sa.String(20), nullable=False),
        sa.Column("status", sa.String(20), nullable=False, server_default="draft"),
        sa.Column("subject", sa.String(50), nullable=False, index=True),
        sa.Column("grade", sa.String(20), nullable=False, index=True),
        sa.Column("difficulty", sa.String(20), nullable=False),
        sa.Column("total_score", sa.Float, default=100.0),
        sa.Column("time_limit_minutes", sa.Integer, nullable=True),
        sa.Column("question_count", sa.Integer, default=0),
        sa.Column("created_by", sa.String(36), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("assigned_to", sa.JSON, default=list),
        sa.Column("is_ai_generated", sa.Boolean, default=False),
        sa.Column("generation_prompt", sa.JSON, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("closed_at", sa.DateTime(timezone=True), nullable=True),
    )

    # Create exam_questions junction table
    op.create_table(
        "exam_questions",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("exam_id", sa.String(36),
                  sa.ForeignKey("exams.id", ondelete="CASCADE"), nullable=False, index=True),
        sa.Column("question_id", sa.String(36),
                  sa.ForeignKey("questions.id"), nullable=False, index=True),
        sa.Column("order", sa.Integer, default=0),
        sa.Column("score", sa.Float, default=1.0),
    )

    # Create submissions table
    op.create_table(
        "submissions",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("student_id", sa.String(36),
                  sa.ForeignKey("users.id"), nullable=False, index=True),
        sa.Column("question_id", sa.String(36),
                  sa.ForeignKey("questions.id"), nullable=False, index=True),
        sa.Column("exam_id", sa.String(36),
                  sa.ForeignKey("exams.id"), nullable=True, index=True),
        sa.Column("student_answer", sa.Text, nullable=False),
        sa.Column("status", sa.String(20), nullable=False, server_default="pending"),
        sa.Column("score", sa.Float, nullable=True),
        sa.Column("max_score", sa.Float, default=1.0),
        sa.Column("is_correct", sa.Boolean, nullable=True),
        sa.Column("feedback", sa.Text, nullable=True),
        sa.Column("grading_details", sa.JSON, nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("submitted_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("graded_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("time_spent_seconds", sa.Integer, nullable=True),
        sa.Column("graded_by_ai", sa.Boolean, default=False),
        sa.Column("graded_by_teacher_id", sa.String(36),
                  sa.ForeignKey("users.id"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    # Create learning_records table
    op.create_table(
        "learning_records",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("student_id", sa.String(36),
                  sa.ForeignKey("users.id"), nullable=False, index=True),
        sa.Column("action", sa.String(30), nullable=False, index=True),
        sa.Column("subject", sa.String(50), nullable=False, index=True),
        sa.Column("knowledge_points", sa.JSON, default=list),
        sa.Column("question_id", sa.String(36),
                  sa.ForeignKey("questions.id"), nullable=True),
        sa.Column("exam_id", sa.String(36),
                  sa.ForeignKey("exams.id"), nullable=True),
        sa.Column("submission_id", sa.String(36),
                  sa.ForeignKey("submissions.id"), nullable=True),
        sa.Column("score", sa.Float, nullable=True),
        sa.Column("is_correct", sa.Boolean, nullable=True),
        sa.Column("time_spent_seconds", sa.Integer, nullable=True),
        sa.Column("metadata", sa.JSON, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    # Create knowledge_mastery table
    op.create_table(
        "knowledge_mastery",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("student_id", sa.String(36),
                  sa.ForeignKey("users.id"), nullable=False, index=True),
        sa.Column("subject", sa.String(50), nullable=False, index=True),
        sa.Column("knowledge_point", sa.String(200), nullable=False, index=True),
        sa.Column("total_attempts", sa.Integer, default=0),
        sa.Column("correct_attempts", sa.Integer, default=0),
        sa.Column("correct_rate", sa.Float, default=0.0),
        sa.Column("mastery_level", sa.Float, default=0.0),
        sa.Column("recent_results", sa.JSON, default=list),
        sa.Column("consecutive_correct", sa.Integer, default=0),
        sa.Column("consecutive_wrong", sa.Integer, default=0),
        sa.Column("needs_review", sa.Boolean, default=False),
        sa.Column("recommended_difficulty", sa.String(20), nullable=True),
        sa.Column("last_practiced_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("knowledge_mastery")
    op.drop_table("learning_records")
    op.drop_table("submissions")
    op.drop_table("exam_questions")
    op.drop_table("exams")
    op.drop_table("questions")
    op.drop_table("users")
