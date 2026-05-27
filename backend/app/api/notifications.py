"""Notifications API routes."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.user import User
from app.api.deps import get_current_user
from app.services.notification_service import (
    get_user_notifications,
    mark_notification_read,
    mark_all_notifications_read,
)

router = APIRouter(prefix="/api/notifications", tags=["Notifications"])


@router.get("", response_model=dict)
async def list_notifications(
    unread_only: bool = Query(default=False),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
):
    """Get notifications for the current user."""
    return await get_user_notifications(
        user_id=str(current_user.id),
        unread_only=unread_only,
        page=page,
        page_size=page_size,
    )


# Static routes must be defined BEFORE parameterized routes
@router.put("/read-all", response_model=dict)
async def read_all_notifications(
    current_user: User = Depends(get_current_user),
):
    """Mark all notifications as read."""
    await mark_all_notifications_read(user_id=str(current_user.id))
    return {"message": "All notifications marked as read"}


@router.put("/{notification_id}/read", response_model=dict)
async def read_notification(
    notification_id: str,
    current_user: User = Depends(get_current_user),
):
    """Mark a notification as read."""
    success = await mark_notification_read(
        user_id=str(current_user.id),
        notification_id=notification_id,
    )
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found",
        )
    return {"message": "Notification marked as read"}
