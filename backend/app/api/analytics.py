"""Analytics API routes for learning data visualization."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.submission import Submission
from app.models.learning_record import LearningRecord, KnowledgeMastery, LearningAction
from app.models.question import Question, Subject
from app.models.user import User, UserRole
from app.api.deps import get_current_user
from app.schemas.analytics import (
    StudentAnalyticsResponse, SubjectAnalytics, KnowledgePointMastery,
    LearningTrendResponse, LearningTrendPoint,
)

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.get("/student", response_model=StudentAnalyticsResponse)
@router.get("/dashboard", response_model=StudentAnalyticsResponse)
async def get_student_dashboard(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get comprehensive learning analytics for the current student."""
    student_id = current_user.id

    # Overall stats
    total_result = await db.execute(
        select(
            func.count(Submission.id),
            func.count().filter(Submission.is_correct == True),
            func.coalesce(func.avg(Submission.score), 0),
        ).where(Submission.student_id == student_id)
    )
    total_count, correct_count, avg_score = total_result.one()

    # Total time spent
    time_result = await db.execute(
        select(func.coalesce(func.sum(Submission.time_spent_seconds), 0))
        .where(Submission.student_id == student_id)
    )
    total_seconds = time_result.scalar()

    # Streak days (simplified: count distinct dates with submissions)
    streak_result = await db.execute(
        select(func.count(func.distinct(func.date(Submission.submitted_at))))
        .where(Submission.student_id == student_id)
    )
    active_days = streak_result.scalar() or 0

    # Per-subject analytics
    subjects_data = []
    all_weak_points = []
    all_strong_points = []

    for subject in Subject:
        sub_result = await db.execute(
            select(
                func.count(Submission.id),
                func.count().filter(Submission.is_correct == True),
                func.coalesce(func.avg(Submission.score), 0),
                func.coalesce(func.sum(Submission.time_spent_seconds), 0),
            )
            .select_from(Submission)
            .join(Question)
            .where(
                Submission.student_id == student_id,
                Question.subject == subject,
            )
        )
        sub_count, sub_correct, sub_avg_score, sub_time = sub_result.one()

        if sub_count == 0:
            continue

        # Knowledge points for this subject
        kp_result = await db.execute(
            select(KnowledgeMastery)
            .where(
                KnowledgeMastery.student_id == student_id,
                KnowledgeMastery.subject == subject,
            )
        )
        knowledge_points = kp_result.scalars().all()

        kp_mastery = []
        for kp in knowledge_points:
            kp_item = KnowledgePointMastery(
                knowledge_point=kp.knowledge_point,
                total_attempts=kp.total_attempts,
                correct_attempts=kp.correct_attempts,
                correct_rate=kp.correct_rate,
                mastery_level=kp.mastery_level,
                needs_review=kp.needs_review,
            )
            kp_mastery.append(kp_item)

            if kp.mastery_level < 0.6:
                all_weak_points.append(kp_item)
            elif kp.mastery_level >= 0.8:
                all_strong_points.append(kp_item)

        subjects_data.append(SubjectAnalytics(
            subject=subject.value,
            total_questions_answered=sub_count,
            correct_count=sub_correct,
            correct_rate=round(sub_correct / sub_count, 2) if sub_count > 0 else 0,
            average_score=round(float(sub_avg_score), 2),
            total_time_spent_minutes=round(sub_time / 60, 1),
            knowledge_points=kp_mastery,
        ))

    return StudentAnalyticsResponse(
        student_id=student_id,
        overall_correct_rate=round(correct_count / total_count, 2) if total_count > 0 else 0,
        total_questions_answered=total_count,
        total_time_spent_minutes=round(total_seconds / 60, 1),
        streak_days=active_days,
        subjects=subjects_data,
        weak_points=sorted(all_weak_points, key=lambda x: x.mastery_level)[:10],
        strong_points=sorted(all_strong_points, key=lambda x: x.mastery_level, reverse=True)[:10],
    )


@router.get("/trends", response_model=LearningTrendResponse)
async def get_learning_trends(
    subject: Optional[str] = None,
    period: str = Query(default="week", regex="^(week|month|year)$"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get learning trends over time."""
    from datetime import datetime, timezone, timedelta

    now = datetime.now(timezone.utc)
    if period == "week":
        start_date = now - timedelta(days=7)
    elif period == "month":
        start_date = now - timedelta(days=30)
    else:
        start_date = now - timedelta(days=365)

    query = (
        select(
            func.date(Submission.submitted_at).label("date"),
            func.count(Submission.id).label("count"),
            func.coalesce(func.avg(Submission.score), 0).label("avg_score"),
            func.coalesce(func.sum(Submission.time_spent_seconds), 0).label("total_time"),
        )
        .where(
            Submission.student_id == current_user.id,
            Submission.submitted_at >= start_date,
        )
    )

    if subject:
        query = query.join(Question).where(Question.subject == subject)

    query = query.group_by(func.date(Submission.submitted_at))
    query = query.order_by(func.date(Submission.submitted_at))

    result = await db.execute(query)
    rows = result.all()

    data_points = []
    for row in rows:
        data_points.append(LearningTrendPoint(
            date=str(row.date),
            questions_answered=row.count,
            correct_rate=round(float(row.avg_score), 2),
            time_spent_minutes=round(row.total_time / 60, 1),
        ))

    return LearningTrendResponse(
        student_id=current_user.id,
        subject=subject,
        period=period,
        data=data_points,
    )
