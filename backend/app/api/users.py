"""User management API routes (admin/teacher)."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.user import User, UserRole
from app.models.submission import Submission
from app.api.deps import get_current_user, get_current_teacher, get_current_admin
from app.schemas.user import UserResponse, UserUpdate

router = APIRouter(prefix="/api/users", tags=["User Management"])


@router.get("", response_model=dict)
async def list_users(
    role: Optional[str] = None,
    grade: Optional[str] = None,
    is_active: Optional[bool] = None,
    search: Optional[str] = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_teacher),
):
    """List users with filters (teachers/admins only)."""
    query = select(User)

    if role:
        query = query.where(User.role == role)
    if grade:
        query = query.where(User.grade == grade)
    if is_active is not None:
        query = query.where(User.is_active == is_active)
    if search:
        query = query.where(
            or_(
                User.username.ilike(f"%{search}%"),
                User.email.ilike(f"%{search}%"),
                User.nickname.ilike(f"%{search}%"),
            )
        )

    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar()

    query = query.order_by(User.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    users = result.scalars().all()

    return {
        "items": [UserResponse.model_validate(u) for u in users],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_teacher),
):
    """Get user details (teachers/admins only)."""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: str,
    user_data: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_teacher),
):
    """Update user details (teachers/admins only)."""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    for field, value in user_data.model_dump(exclude_unset=True).items():
        setattr(user, field, value)
    await db.flush()
    await db.refresh(user)
    return user


@router.put("/{user_id}/toggle-active", response_model=UserResponse)
async def toggle_user_active(
    user_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin),
):
    """Activate/deactivate a user (admins only)."""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if user.id == current_user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot deactivate yourself")

    user.is_active = not user.is_active
    await db.flush()
    await db.refresh(user)
    return user


@router.get("/{user_id}/stats", response_model=dict)
async def get_user_stats(
    user_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_teacher),
):
    """Get learning statistics for a specific student (teachers/admins only)."""
    # Verify user exists and is a student
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    # Get submission stats
    stats_result = await db.execute(
        select(
            func.count(Submission.id),
            func.count().filter(Submission.is_correct == True),
            func.coalesce(func.avg(Submission.score), 0),
            func.coalesce(func.sum(Submission.time_spent_seconds), 0),
        ).where(Submission.student_id == user_id)
    )
    total_count, correct_count, avg_score, total_time = stats_result.one()

    return {
        "user_id": str(user_id),
        "username": user.username,
        "role": user.role.value,
        "total_questions_answered": total_count,
        "correct_count": correct_count,
        "correct_rate": round(correct_count / total_count, 2) if total_count > 0 else 0,
        "average_score": round(float(avg_score), 2),
        "total_time_spent_minutes": round(total_time / 60, 1),
    }
