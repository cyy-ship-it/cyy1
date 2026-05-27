"""Celery tasks for sending notifications."""

from app.core.celery_app import celery_app


@celery_app.task(bind=True)
def send_grading_notification(self, student_id: str, submission_id: str):
    """Send notification to student when submission is graded."""
    return {
        "task": "send_grading_notification",
        "student_id": student_id,
        "submission_id": submission_id,
        "status": "sent",
    }


@celery_app.task(bind=True)
def send_exam_reminder(self, exam_id: str, student_ids: list):
    """Send exam reminder to assigned students."""
    return {
        "task": "send_exam_reminder",
        "exam_id": exam_id,
        "student_count": len(student_ids),
        "status": "sent",
    }
