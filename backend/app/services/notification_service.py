"""Notification service for in-app notifications."""

import uuid
from datetime import datetime, timezone
from typing import Optional, List

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db


# In-memory notification store (would use DB in production)
_notifications: dict = {}  # user_id -> list of notifications


class Notification:
    """Simple notification model."""
    def __init__(self, user_id: str, title: str, message: str, notification_type: str = "info"):
        self.id = str(uuid.uuid4())
        self.user_id = user_id
        self.title = title
        self.message = message
        self.notification_type = notification_type  # "info", "success", "warning", "grading", "exam"
        self.is_read = False
        self.created_at = datetime.now(timezone.utc)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "message": self.message,
            "type": self.notification_type,
            "is_read": self.is_read,
            "created_at": self.created_at.isoformat(),
        }


async def create_notification(
    user_id: str,
    title: str,
    message: str,
    notification_type: str = "info",
):
    """Create a notification for a user."""
    notification = Notification(user_id, title, message, notification_type)
    if user_id not in _notifications:
        _notifications[user_id] = []
    _notifications[user_id].append(notification)
    # Keep only last 100 notifications per user
    if len(_notifications[user_id]) > 100:
        _notifications[user_id] = _notifications[user_id][-100:]
    return notification


async def get_user_notifications(
    user_id: str,
    unread_only: bool = False,
    page: int = 1,
    page_size: int = 20,
) -> dict:
    """Get notifications for a user."""
    notifications = _notifications.get(user_id, [])
    if unread_only:
        notifications = [n for n in notifications if not n.is_read]

    total = len(notifications)
    start = (page - 1) * page_size
    end = start + page_size
    items = [n.to_dict() for n in reversed(notifications)][start:end]

    return {
        "items": items,
        "total": total,
        "unread_count": len([n for n in _notifications.get(user_id, []) if not n.is_read]),
        "page": page,
        "page_size": page_size,
    }


async def mark_notification_read(user_id: str, notification_id: str) -> bool:
    """Mark a notification as read."""
    notifications = _notifications.get(user_id, [])
    for n in notifications:
        if n.id == notification_id:
            n.is_read = True
            return True
    return False


async def mark_all_notifications_read(user_id: str):
    """Mark all notifications as read for a user."""
    notifications = _notifications.get(user_id, [])
    for n in notifications:
        n.is_read = True


async def notify_grading_complete(student_id: str, submission_id: str):
    """Notify student that their submission has been graded."""
    await create_notification(
        user_id=student_id,
        title="批改完成",
        message="你的作业已被批改，请查看结果。",
        notification_type="grading",
    )


async def notify_exam_published(student_ids: list, exam_title: str):
    """Notify students that an exam has been published."""
    for student_id in student_ids:
        await create_notification(
            user_id=str(student_id),
            title="新考试发布",
            message=f"考试「{exam_title}」已发布，请及时参加。",
            notification_type="exam",
        )
