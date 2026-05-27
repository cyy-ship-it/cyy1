"""Data export service for generating Excel/CSV reports."""

import io
import csv
from datetime import datetime
from typing import List, Dict, Any, Optional

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload


async def export_submissions_to_csv(
    submissions_data: List[Dict[str, Any]],
) -> io.StringIO:
    """Export submission data to CSV format."""
    output = io.StringIO()
    writer = csv.writer(output)

    # Header
    writer.writerow([
        "Submission ID", "Student Name", "Question Content",
        "Student Answer", "Correct Answer", "Score", "Max Score",
        "Is Correct", "Feedback", "Submitted At",
    ])

    # Data rows
    for item in submissions_data:
        writer.writerow([
            item.get("submission_id", ""),
            item.get("student_name", ""),
            item.get("question_content", ""),
            item.get("student_answer", ""),
            item.get("correct_answer", ""),
            item.get("score", ""),
            item.get("max_score", ""),
            item.get("is_correct", ""),
            item.get("feedback", ""),
            item.get("submitted_at", ""),
        ])

    output.seek(0)
    return output


async def export_exam_results_to_csv(
    exam_data: Dict[str, Any],
    results: List[Dict[str, Any]],
) -> io.StringIO:
    """Export exam results to CSV format."""
    output = io.StringIO()
    writer = csv.writer(output)

    # Exam info header
    writer.writerow(["Exam:", exam_data.get("title", "")])
    writer.writerow(["Subject:", exam_data.get("subject", "")])
    writer.writerow(["Grade:", exam_data.get("grade", "")])
    writer.writerow([])

    # Results header
    writer.writerow([
        "Student Name", "Question", "Score", "Max Score",
        "Is Correct", "Feedback",
    ])

    # Data rows
    for item in results:
        writer.writerow([
            item.get("student_name", ""),
            item.get("question_content", ""),
            item.get("score", ""),
            item.get("max_score", ""),
            item.get("is_correct", ""),
            item.get("feedback", ""),
        ])

    output.seek(0)
    return output


async def export_knowledge_mastery_to_csv(
    mastery_data: List[Dict[str, Any]],
) -> io.StringIO:
    """Export knowledge mastery data to CSV format."""
    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "Knowledge Point", "Subject", "Total Attempts",
        "Correct Attempts", "Correct Rate", "Mastery Level",
        "Needs Review", "Recommended Difficulty",
    ])

    for item in mastery_data:
        writer.writerow([
            item.get("knowledge_point", ""),
            item.get("subject", ""),
            item.get("total_attempts", 0),
            item.get("correct_attempts", 0),
            item.get("correct_rate", 0),
            item.get("mastery_level", 0),
            item.get("needs_review", False),
            item.get("recommended_difficulty", ""),
        ])

    output.seek(0)
    return output
