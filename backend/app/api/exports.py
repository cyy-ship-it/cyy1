"""Data export API routes."""

import io
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.models.user import User
from app.models.submission import Submission
from app.models.exam import Exam
from app.models.learning_record import KnowledgeMastery
from app.api.deps import get_current_user, get_current_teacher
from app.services.export_service import (
    export_submissions_to_csv,
    export_exam_results_to_csv,
    export_knowledge_mastery_to_csv,
)

router = APIRouter(prefix="/api/exports", tags=["Data Export"])


def _iter_csv(csv_buffer: "io.StringIO"):
    """Iterate over StringIO content encoded as bytes."""
    csv_buffer.seek(0)
    yield csv_buffer.getvalue().encode("utf-8-sig")


@router.get("/submissions")
async def export_submissions(
    exam_id: Optional[str] = None,
    student_id: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_teacher),
):
    """Export submissions data as CSV (teachers/admins only)."""
    query = select(Submission).options(
        selectinload(Submission.student),
        selectinload(Submission.question),
    )

    if exam_id:
        query = query.where(Submission.exam_id == exam_id)
    if student_id:
        query = query.where(Submission.student_id == student_id)

    result = await db.execute(query.order_by(Submission.submitted_at.desc()))
    submissions = result.scalars().all()

    items = []
    for s in submissions:
        items.append({
            "submission_id": str(s.id),
            "student_name": s.student.nickname or s.student.username,
            "question_content": s.question.content[:100] if s.question.content else "",
            "student_answer": s.student_answer[:200] if s.student_answer else "",
            "correct_answer": s.question.answer[:200] if s.question.answer else "",
            "score": s.score,
            "max_score": s.max_score,
            "is_correct": s.is_correct,
            "feedback": s.feedback[:200] if s.feedback else "",
            "submitted_at": s.submitted_at.isoformat() if s.submitted_at else "",
        })

    csv_file = await export_submissions_to_csv(items)
    return StreamingResponse(
        _iter_csv(csv_file),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=submissions_{exam_id or 'all'}.csv"},
    )


@router.get("/exam/{exam_id}/results")
async def export_exam_results(
    exam_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_teacher),
):
    """Export exam results as CSV (teachers/admins only)."""
    result = await db.execute(select(Exam).where(Exam.id == exam_id))
    exam = result.scalar_one_or_none()
    if not exam:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Exam not found")

    query = (
        select(Submission)
        .where(Submission.exam_id == exam_id)
        .options(
            selectinload(Submission.student),
            selectinload(Submission.question),
        )
    )
    result = await db.execute(query)
    submissions = result.scalars().all()

    exam_data = {
        "title": exam.title,
        "subject": exam.subject.value,
        "grade": exam.grade,
    }

    items = []
    for s in submissions:
        items.append({
            "student_name": s.student.nickname or s.student.username,
            "question_content": s.question.content[:100] if s.question.content else "",
            "score": s.score,
            "max_score": s.max_score,
            "is_correct": s.is_correct,
            "feedback": s.feedback[:200] if s.feedback else "",
        })

    csv_file = await export_exam_results_to_csv(exam_data, items)
    return StreamingResponse(
        _iter_csv(csv_file),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=exam_{exam_id}_results.csv"},
    )


@router.get("/knowledge-mastery/{student_id}")
async def export_knowledge_mastery(
    student_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_teacher),
):
    """Export student knowledge mastery data as CSV (teachers/admins only)."""
    result = await db.execute(
        select(KnowledgeMastery).where(KnowledgeMastery.student_id == student_id)
    )
    mastery_records = result.scalars().all()

    items = []
    for m in mastery_records:
        items.append({
            "knowledge_point": m.knowledge_point,
            "subject": m.subject.value,
            "total_attempts": m.total_attempts,
            "correct_attempts": m.correct_attempts,
            "correct_rate": m.correct_rate,
            "mastery_level": m.mastery_level,
            "needs_review": m.needs_review,
            "recommended_difficulty": m.recommended_difficulty or "",
        })

    csv_file = await export_knowledge_mastery_to_csv(items)
    return StreamingResponse(
        _iter_csv(csv_file),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=knowledge_mastery_{student_id}.csv"},
    )
