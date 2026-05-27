"""AI Tutor chat API routes."""

from typing import Optional, List

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.user import User
from app.models.learning_record import LearningRecord, LearningAction
from app.models.question import Subject
from app.api.deps import get_current_user

router = APIRouter(prefix="/api/tutor", tags=["AI Tutor"])


class ChatMessage(BaseModel):
    role: str = Field(..., pattern="^(user|assistant|system)$")
    content: str


class TutorRequest(BaseModel):
    message: str
    subject: Optional[str] = None
    grade: Optional[str] = None
    history: Optional[List[ChatMessage]] = None


class TutorResponse(BaseModel):
    reply: str
    subject: Optional[str] = None
    knowledge_points: Optional[List[str]] = None


@router.post("/chat", response_model=TutorResponse)
async def chat_with_tutor(
    request: TutorRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Chat with AI tutor for learning assistance."""
    from app.services.ai_service import chat_tutor

    # Convert history to dict format
    history_dict = None
    if request.history:
        history_dict = [{"role": msg.role, "content": msg.content} for msg in request.history]

    reply = await chat_tutor(
        student_question=request.message,
        subject=request.subject,
        grade=request.grade or current_user.grade,
        history=history_dict,
    )

    # Record the interaction
    if request.subject:
        try:
            subject_enum = Subject(request.subject)
        except ValueError:
            subject_enum = None
    else:
        subject_enum = None

    record = LearningRecord(
        student_id=current_user.id,
        action=LearningAction.ASKED_AI,
        subject=subject_enum or Subject.MATH,
        extra_metadata={"question": request.message[:500], "reply_length": len(reply)},
    )
    db.add(record)

    return TutorResponse(
        reply=reply,
        subject=request.subject,
    )
