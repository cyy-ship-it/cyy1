"""Question management API routes."""

from typing import Optional, List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func, or_, String
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.question import Question, Subject, Difficulty, QuestionType
from app.models.user import User
from app.api.deps import get_current_user, get_current_teacher
from app.schemas.question import (
    QuestionCreate, QuestionUpdate, QuestionResponse,
    QuestionGenerateRequest, QuestionSearchParams,
)

router = APIRouter(prefix="/api/questions", tags=["Questions"])


# ── Static routes (must be defined BEFORE parameterized /{question_id} routes) ──

@router.get("", response_model=dict)
async def search_questions(
    subject: Optional[Subject] = None,
    grade: Optional[str] = None,
    difficulty: Optional[Difficulty] = None,
    question_type: Optional[QuestionType] = None,
    chapter: Optional[str] = None,
    knowledge_point: Optional[str] = None,
    is_public: Optional[bool] = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Search questions with filters and pagination."""
    query = select(Question)

    if subject:
        query = query.where(Question.subject == subject)
    if grade:
        query = query.where(Question.grade == grade)
    if difficulty:
        query = query.where(Question.difficulty == difficulty)
    if question_type:
        query = query.where(Question.question_type == question_type)
    if chapter:
        query = query.where(Question.chapter == chapter)
    if knowledge_point:
        query = query.where(
            Question.knowledge_points.cast(String).ilike(f"%{knowledge_point}%")
        )
    if is_public is not None:
        query = query.where(Question.is_public == is_public)

    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar()

    # Paginate
    query = query.order_by(Question.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    questions = result.scalars().all()

    return {
        "items": [QuestionResponse.model_validate(q) for q in questions],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.post("", response_model=QuestionResponse, status_code=status.HTTP_201_CREATED)
async def create_question(
    question_data: QuestionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_teacher),
):
    """Create a new question (teachers/admins only)."""
    question = Question(
        **question_data.model_dump(),
        created_by=current_user.id,
        source="teacher_created",
    )
    db.add(question)
    await db.flush()
    await db.refresh(question)
    return question


@router.post("/generate", response_model=List[QuestionResponse], status_code=status.HTTP_201_CREATED)
async def generate_questions(
    request: QuestionGenerateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_teacher),
):
    """Generate questions using AI (teachers/admins only)."""
    from app.services.ai_service import generate_questions_ai

    questions_data = await generate_questions_ai(
        subject=request.subject,
        grade=request.grade,
        difficulty=request.difficulty,
        question_type=request.question_type,
        chapter=request.chapter,
        knowledge_points=request.knowledge_points,
        count=request.count,
        include_explanation=request.include_explanation,
    )

    created_questions = []
    for q_data in questions_data:
        question = Question(
            **q_data,
            created_by=current_user.id,
            is_ai_generated=True,
            source="ai_generated",
        )
        db.add(question)
        created_questions.append(question)

    await db.flush()
    for q in created_questions:
        await db.refresh(q)

    return created_questions


# ── Parameterized routes ──

@router.get("/{question_id}", response_model=QuestionResponse)
async def get_question(
    question_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a single question by ID."""
    result = await db.execute(select(Question).where(Question.id == question_id))
    question = result.scalar_one_or_none()
    if not question:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found")
    return question


@router.put("/{question_id}", response_model=QuestionResponse)
async def update_question(
    question_id: str,
    question_data: QuestionUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_teacher),
):
    """Update a question (teachers/admins only)."""
    result = await db.execute(select(Question).where(Question.id == question_id))
    question = result.scalar_one_or_none()
    if not question:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found")

    for field, value in question_data.model_dump(exclude_unset=True).items():
        setattr(question, field, value)

    await db.flush()
    await db.refresh(question)
    return question


@router.delete("/{question_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_question(
    question_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_teacher),
):
    """Delete a question (teachers/admins only)."""
    result = await db.execute(select(Question).where(Question.id == question_id))
    question = result.scalar_one_or_none()
    if not question:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found")

    await db.delete(question)
    await db.flush()
