"""Manual grading and review API routes."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.models.submission import Submission, SubmissionStatus
from app.models.question import Question
from app.models.user import User, UserRole
from app.api.deps import get_current_user, get_current_teacher

router = APIRouter(prefix="/api/grading", tags=["Manual Grading"])


class ManualGradeRequest(BaseModel):
    """Request schema for manual grading."""
    score: float = Field(..., ge=0)
    feedback: str = Field(..., min_length=1)
    grading_details: Optional[dict] = None


@router.get("/pending", response_model=dict)
async def list_pending_reviews(
    subject: Optional[str] = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_teacher),
):
    """List submissions pending manual review (teachers/admins only)."""
    query = (
        select(Submission)
        .where(Submission.status == SubmissionStatus.REVIEWING)
        .options(
            selectinload(Submission.student),
            selectinload(Submission.question),
        )
        .order_by(Submission.submitted_at.asc())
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
            "student_id": str(s.student_id),
            "student_name": s.student.nickname or s.student.username,
            "question_id": str(s.question_id),
            "question_content": s.question.content[:200] if s.question.content else "",
            "question_type": s.question.question_type.value,
            "student_answer": s.student_answer,
            "correct_answer": s.question.answer,
            "max_score": s.max_score,
            "submitted_at": s.submitted_at.isoformat() if s.submitted_at else None,
        })

    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.get("/submissions", response_model=dict)
async def list_all_submissions_for_grading(
    status_filter: Optional[str] = None,
    student_id: Optional[str] = None,
    exam_id: Optional[str] = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_teacher),
):
    """List all submissions for grading overview (teachers/admins only)."""
    query = (
        select(Submission)
        .options(
            selectinload(Submission.student),
            selectinload(Submission.question),
        )
    )

    if status_filter:
        query = query.where(Submission.status == status_filter)
    if student_id:
        query = query.where(Submission.student_id == student_id)
    if exam_id:
        query = query.where(Submission.exam_id == exam_id)

    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar()

    query = query.order_by(Submission.submitted_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    submissions = result.scalars().all()

    items = []
    for s in submissions:
        items.append({
            "submission_id": str(s.id),
            "student_id": str(s.student_id),
            "student_name": s.student.nickname or s.student.username,
            "question_id": str(s.question_id),
            "status": s.status.value,
            "score": s.score,
            "max_score": s.max_score,
            "is_correct": s.is_correct,
            "graded_by_ai": s.graded_by_ai,
            "submitted_at": s.submitted_at.isoformat() if s.submitted_at else None,
            "graded_at": s.graded_at.isoformat() if s.graded_at else None,
        })

    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.get("/{submission_id}", response_model=dict)
async def get_submission_detail(
    submission_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_teacher),
):
    """Get detailed submission info for manual grading."""
    result = await db.execute(
        select(Submission)
        .where(Submission.id == submission_id)
        .options(
            selectinload(Submission.student),
            selectinload(Submission.question),
        )
    )
    submission = result.scalar_one_or_none()
    if not submission:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Submission not found")

    return {
        "submission_id": str(submission.id),
        "student": {
            "id": str(submission.student.id),
            "username": submission.student.username,
            "nickname": submission.student.nickname,
        },
        "question": {
            "id": str(submission.question.id),
            "content": submission.question.content,
            "question_type": submission.question.question_type.value,
            "options": submission.question.options,
            "answer": submission.question.answer,
            "explanation": submission.question.explanation,
            "difficulty": submission.question.difficulty.value,
            "subject": submission.question.subject.value,
            "max_score": submission.max_score,
        },
        "student_answer": submission.student_answer,
        "status": submission.status.value,
        "current_score": submission.score,
        "current_feedback": submission.feedback,
        "grading_details": submission.grading_details,
        "graded_by_ai": submission.graded_by_ai,
        "submitted_at": submission.submitted_at.isoformat() if submission.submitted_at else None,
        "graded_at": submission.graded_at.isoformat() if submission.graded_at else None,
    }


@router.put("/{submission_id}/grade", response_model=dict)
async def manual_grade(
    submission_id: str,
    grade_data: ManualGradeRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_teacher),
):
    """Manually grade a submission (teachers/admins only)."""
    result = await db.execute(
        select(Submission)
        .where(Submission.id == submission_id)
        .options(selectinload(Submission.question))
    )
    submission = result.scalar_one_or_none()
    if not submission:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Submission not found")

    # Validate score
    if grade_data.score > submission.max_score:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Score must be between 0 and {submission.max_score}",
        )

    # Update submission
    from datetime import datetime, timezone
    submission.status = SubmissionStatus.GRADED
    submission.score = grade_data.score
    submission.is_correct = grade_data.score >= submission.max_score * 0.6  # 60% threshold
    submission.feedback = grade_data.feedback
    submission.grading_details = grade_data.grading_details or {
        "method": "manual",
        "graded_by": str(current_user.id),
        "teacher_name": current_user.nickname or current_user.username,
    }
    submission.graded_at = datetime.now(timezone.utc)
    submission.graded_by_ai = False
    submission.graded_by_teacher_id = current_user.id

    await db.flush()
    await db.refresh(submission)

    return {
        "submission_id": str(submission.id),
        "score": submission.score,
        "max_score": submission.max_score,
        "is_correct": submission.is_correct,
        "feedback": submission.feedback,
        "status": submission.status.value,
        "graded_by": current_user.nickname or current_user.username,
    }


@router.post("/{submission_id}/request-review", response_model=dict)
async def request_manual_review(
    submission_id: str,
    reason: str = "",
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Request manual review for a graded submission (students)."""
    result = await db.execute(
        select(Submission).where(Submission.id == submission_id)
    )
    submission = result.scalar_one_or_none()
    if not submission:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Submission not found")

    if submission.student_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only request review for your own submissions",
        )

    submission.status = SubmissionStatus.REVIEWING
    await db.flush()

    return {
        "message": "Review requested successfully",
        "submission_id": str(submission_id),
        "status": submission.status.value,
    }
