"""Celery tasks for async grading operations."""

from app.core.celery_app import celery_app


@celery_app.task(bind=True, max_retries=3)
def batch_grade_submissions(self, submission_ids: list):
    """Batch grade multiple submissions asynchronously."""
    # This would use SQLAlchemy sync session to grade submissions
    # For now, it's a placeholder that tracks the task
    return {
        "task": "batch_grade",
        "submission_count": len(submission_ids),
        "status": "queued",
    }


@celery_app.task(bind=True, max_retries=2)
def generate_questions_async(self, params: dict):
    """Generate questions asynchronously using AI."""
    return {
        "task": "generate_questions",
        "params": params,
        "status": "queued",
    }
