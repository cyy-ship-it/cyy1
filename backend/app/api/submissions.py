"""Submission and grading API routes."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.models.submission import Submission, SubmissionStatus
from app.models.question import Question
from app.models.user import User, UserRole
from app.api.deps import get_current_user
from app.schemas.submission import SubmissionCreate, SubmissionResponse

router = APIRouter(prefix="/api/submissions", tags=["Submissions"])


@router.post("", response_model=SubmissionResponse, status_code=status.HTTP_201_CREATED)
async def submit_answer(
    submission_data: SubmissionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Submit an answer to a question and get it graded."""
    from app.services.grading_service import grade_submission

    # Verify question exists
    result = await db.execute(select(Question).where(Question.id == submission_data.question_id))
    question = result.scalar_one_or_none()
    if not question:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found")

    # Create submission
    submission = Submission(
        student_id=current_user.id,
        question_id=submission_data.question_id,
        exam_id=submission_data.exam_id,
        student_answer=submission_data.student_answer,
        max_score=question.score,
        time_spent_seconds=submission_data.time_spent_seconds,
    )
    db.add(submission)
    await db.flush()

    # Auto-grade
    grading_result = await grade_submission(submission, question, db)
    await db.flush()
    await db.refresh(submission)

    return submission


@router.get("", response_model=dict)
async def list_submissions(
    question_id: Optional[str] = None,
    exam_id: Optional[str] = None,
    status_filter: Optional[str] = None,
    is_correct: Optional[bool] = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List submissions (students see own, teachers see all)."""
    query = select(Submission)

    if current_user.role == UserRole.STUDENT:
        query = query.where(Submission.student_id == current_user.id)
    elif current_user.role == UserRole.TEACHER:
        # Teachers see submissions from students in their classes
        pass  # For now, teachers see all

    if question_id:
        query = query.where(Submission.question_id == question_id)
    if exam_id:
        query = query.where(Submission.exam_id == exam_id)
    if status_filter:
        query = query.where(Submission.status == status_filter)
    if is_correct is not None:
        query = query.where(Submission.is_correct == is_correct)

    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar()

    query = query.order_by(Submission.submitted_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    submissions = result.scalars().all()

    return {
        "items": [SubmissionResponse.model_validate(s) for s in submissions],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.get("/wrong-questions", response_model=dict)
async def get_wrong_questions(
    subject: Optional[str] = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get student's wrong questions (错题本)."""
    query = (
        select(Submission)
        .where(
            Submission.student_id == current_user.id,
            Submission.is_correct == False,
        )
        .options(selectinload(Submission.question))
        .order_by(Submission.submitted_at.desc())
    )

    if subject:
        query = query.join(Question).where(Question.subject == subject)

    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar()

    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    submissions = result.scalars().all()

    items = []
    for s in submissions:
        items.append({
            "submission_id": str(s.id),
            "question_id": str(s.question_id),
            "student_answer": s.student_answer,
            "correct_answer": s.question.answer,
            "feedback": s.feedback,
            "subject": s.question.subject.value,
            "difficulty": s.question.difficulty.value,
            "knowledge_points": s.question.knowledge_points,
            "content": s.question.content,
            "explanation": s.question.explanation,
            "submitted_at": s.submitted_at.isoformat() if s.submitted_at else None,
        })

    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
    }
