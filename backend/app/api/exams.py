"""Exam management API routes."""

from typing import Optional, List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.models.exam import Exam, ExamQuestion, ExamType, ExamStatus
from app.models.question import Question, Subject, Difficulty
from app.models.user import User, UserRole
from app.api.deps import get_current_user, get_current_teacher
from app.schemas.exam import (
    ExamCreate, ExamUpdate, ExamGenerateRequest, ExamResponse,
    ExamDetailResponse, ExamSubmitRequest,
)
from app.schemas.submission import SubmissionCreate, SubmissionResponse

router = APIRouter(prefix="/api/exams", tags=["Exams"])


# ── Static routes (must be defined BEFORE parameterized /{exam_id} routes) ──

@router.get("", response_model=dict)
async def list_exams(
    subject: Optional[Subject] = None,
    grade: Optional[str] = None,
    exam_type: Optional[ExamType] = None,
    status: Optional[ExamStatus] = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List exams with filters."""
    query = select(Exam)

    if subject:
        query = query.where(Exam.subject == subject)
    if grade:
        query = query.where(Exam.grade == grade)
    if exam_type:
        query = query.where(Exam.exam_type == exam_type)
    if status:
        query = query.where(Exam.status == status)

    # Students only see published exams assigned to them or public
    if current_user.role == UserRole.STUDENT:
        query = query.where(
            Exam.status == ExamStatus.PUBLISHED,
            or_(
                Exam.assigned_to.contains(current_user.id),
                Exam.exam_type.in_([ExamType.PRACTICE, ExamType.QUIZ]),
            ),
        )

    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar()

    query = query.order_by(Exam.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    exams = result.scalars().all()

    return {
        "items": [ExamResponse.model_validate(e) for e in exams],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.post("", response_model=ExamResponse, status_code=status.HTTP_201_CREATED)
async def create_exam(
    exam_data: ExamCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_teacher),
):
    """Create a new exam (teachers/admins only)."""
    exam = Exam(
        title=exam_data.title,
        description=exam_data.description,
        exam_type=exam_data.exam_type,
        subject=exam_data.subject,
        grade=exam_data.grade,
        difficulty=exam_data.difficulty,
        total_score=exam_data.total_score,
        time_limit_minutes=exam_data.time_limit_minutes,
        question_count=len(exam_data.question_ids),
        created_by=current_user.id,
    )
    db.add(exam)
    await db.flush()

    # Add questions
    for idx, qid in enumerate(exam_data.question_ids):
        eq = ExamQuestion(
            exam_id=exam.id,
            question_id=qid,
            order=idx,
        )
        db.add(eq)

    await db.flush()
    await db.refresh(exam)
    return exam


@router.post("/generate", response_model=ExamResponse, status_code=status.HTTP_201_CREATED)
async def generate_exam(
    request: ExamGenerateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_teacher),
):
    """Generate an exam using AI (teachers/admins only)."""
    from app.services.ai_service import generate_exam_ai

    exam_data, questions_data = await generate_exam_ai(
        title=request.title,
        subject=request.subject,
        grade=request.grade,
        difficulty=request.difficulty,
        question_count=request.question_count,
        chapters=request.chapters,
        knowledge_points=request.knowledge_points,
        include_explanation=request.include_explanation,
    )

    exam = Exam(
        title=exam_data["title"],
        description=exam_data.get("description"),
        exam_type=request.exam_type,
        subject=request.subject,
        grade=request.grade,
        difficulty=request.difficulty,
        total_score=request.total_score,
        time_limit_minutes=request.time_limit_minutes,
        question_count=len(questions_data),
        created_by=current_user.id,
        is_ai_generated=True,
        generation_prompt=request.model_dump(),
    )
    db.add(exam)
    await db.flush()

    for idx, q_data in enumerate(questions_data):
        question = Question(
            **q_data,
            created_by=current_user.id,
            is_ai_generated=True,
            source="ai_generated",
        )
        db.add(question)
        await db.flush()

        eq = ExamQuestion(
            exam_id=exam.id,
            question_id=question.id,
            order=idx,
            score=q_data.get("score", 1.0),
        )
        db.add(eq)

    await db.flush()
    await db.refresh(exam)
    return exam


# ── Parameterized routes ──

@router.get("/{exam_id}", response_model=ExamDetailResponse)
async def get_exam(
    exam_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get exam details with questions."""
    result = await db.execute(
        select(Exam)
        .where(Exam.id == exam_id)
        .options(selectinload(Exam.questions).selectinload(ExamQuestion.question))
    )
    exam = result.scalar_one_or_none()
    if not exam:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Exam not found")

    exam_data = ExamDetailResponse.model_validate(exam)
    exam_data.questions = [
        {
            "id": eq.question.id,
            "order": eq.order,
            "score": eq.score,
            "content": eq.question.content,
            "question_type": eq.question.question_type.value,
            "options": eq.question.options,
            "difficulty": eq.question.difficulty.value,
            "knowledge_points": eq.question.knowledge_points,
        }
        for eq in sorted(exam.questions, key=lambda x: x.order)
    ]
    return exam_data


@router.put("/{exam_id}", response_model=ExamResponse)
async def update_exam(
    exam_id: str,
    exam_data: ExamUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_teacher),
):
    """Update exam details and questions (teachers/admins only)."""
    result = await db.execute(
        select(Exam)
        .where(Exam.id == exam_id)
        .options(selectinload(Exam.questions))
    )
    exam = result.scalar_one_or_none()
    if not exam:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Exam not found")

    if exam.status == ExamStatus.PUBLISHED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot modify a published exam",
        )

    # Update exam fields
    update_data = exam_data.model_dump(exclude_unset=True, exclude={"question_ids"})
    for field, value in update_data.items():
        setattr(exam, field, value)

    # Update questions if provided
    if exam_data.question_ids is not None:
        # Remove existing question links
        for eq in exam.questions:
            await db.delete(eq)
        await db.flush()

        # Add new question links
        for idx, qid in enumerate(exam_data.question_ids):
            eq = ExamQuestion(
                exam_id=exam.id,
                question_id=qid,
                order=idx,
            )
            db.add(eq)

        exam.question_count = len(exam_data.question_ids)

    await db.flush()
    await db.refresh(exam)
    return exam


@router.delete("/{exam_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_exam(
    exam_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_teacher),
):
    """Delete an exam (teachers/admins only)."""
    result = await db.execute(select(Exam).where(Exam.id == exam_id))
    exam = result.scalar_one_or_none()
    if not exam:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Exam not found")

    await db.delete(exam)
    await db.flush()


@router.post("/{exam_id}/submit", response_model=dict)
async def submit_exam(
    exam_id: str,
    submit_data: ExamSubmitRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Submit answers for an exam and get grading results."""
    from app.services.grading_service import grade_submission

    result = await db.execute(
        select(Exam).where(Exam.id == exam_id).options(
            selectinload(Exam.questions).selectinload(ExamQuestion.question)
        )
    )
    exam = result.scalar_one_or_none()
    if not exam:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Exam not found")

    if exam.status != ExamStatus.PUBLISHED:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Exam is not published")

    results = []
    total_score = 0.0
    max_score = 0.0

    for answer in submit_data.answers:
        question_id = answer.get("question_id")
        student_answer = answer.get("answer", "")

        # Find the question in exam
        eq = next((q for q in exam.questions if str(q.question_id) == str(question_id)), None)
        if not eq:
            continue

        # Create submission
        from app.models.submission import Submission
        submission = Submission(
            student_id=current_user.id,
            question_id=eq.question_id,
            exam_id=exam_id,
            student_answer=student_answer,
            max_score=eq.score,
            time_spent_seconds=submit_data.time_spent_seconds,
        )
        db.add(submission)
        await db.flush()

        # Grade the submission
        grading_result = await grade_submission(submission, eq.question, db)
        results.append(grading_result)
        total_score += grading_result["score"]
        max_score += eq.score

    await db.flush()

    return {
        "exam_id": str(exam_id),
        "total_score": total_score,
        "max_score": max_score,
        "percentage": round((total_score / max_score * 100), 1) if max_score > 0 else 0,
        "results": results,
    }


@router.put("/{exam_id}/publish", response_model=ExamResponse)
async def publish_exam(
    exam_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_teacher),
):
    """Publish an exam (teachers/admins only)."""
    result = await db.execute(select(Exam).where(Exam.id == exam_id))
    exam = result.scalar_one_or_none()
    if not exam:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Exam not found")

    exam.status = ExamStatus.PUBLISHED
    from datetime import datetime, timezone
    exam.published_at = datetime.now(timezone.utc)
    await db.flush()
    await db.refresh(exam)
    return exam


@router.put("/{exam_id}/close", response_model=ExamResponse)
async def close_exam(
    exam_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_teacher),
):
    """Close an exam (teachers/admins only)."""
    result = await db.execute(select(Exam).where(Exam.id == exam_id))
    exam = result.scalar_one_or_none()
    if not exam:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Exam not found")

    exam.status = ExamStatus.CLOSED
    from datetime import datetime, timezone
    exam.closed_at = datetime.now(timezone.utc)
    await db.flush()
    await db.refresh(exam)
    return exam


@router.get("/{exam_id}/results", response_model=dict)
async def get_exam_results(
    exam_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get exam results for the current user or all students (teachers)."""
    from app.models.submission import Submission

    result = await db.execute(select(Exam).where(Exam.id == exam_id))
    exam = result.scalar_one_or_none()
    if not exam:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Exam not found")

    query = (
        select(Submission)
        .where(Submission.exam_id == exam_id)
        .options(selectinload(Submission.student), selectinload(Submission.question))
    )

    if current_user.role == UserRole.STUDENT:
        query = query.where(Submission.student_id == current_user.id)

    result = await db.execute(query.order_by(Submission.submitted_at.desc()))
    submissions = result.scalars().all()

    items = []
    for s in submissions:
        items.append({
            "submission_id": str(s.id),
            "student_id": str(s.student_id),
            "student_name": s.student.nickname or s.student.username,
            "question_id": str(s.question_id),
            "score": s.score,
            "max_score": s.max_score,
            "is_correct": s.is_correct,
            "feedback": s.feedback,
            "submitted_at": s.submitted_at.isoformat() if s.submitted_at else None,
        })

    return {
        "exam_id": str(exam_id),
        "exam_title": exam.title,
        "total_submissions": len(items),
        "items": items,
    }
