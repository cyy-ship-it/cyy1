"""Celery tasks for data export."""

from app.core.celery_app import celery_app


@celery_app.task(bind=True)
def export_exam_results(self, exam_id: str, format: str = "excel"):
    """Export exam results asynchronously."""
    return {
        "task": "export_exam_results",
        "exam_id": exam_id,
        "format": format,
        "status": "queued",
    }


@celery_app.task(bind=True)
def export_student_report(self, student_id: str, format: str = "pdf"):
    """Export student learning report asynchronously."""
    return {
        "task": "export_student_report",
        "student_id": student_id,
        "format": format,
        "status": "queued",
    }
