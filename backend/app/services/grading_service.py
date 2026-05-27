"""Grading service - handles automatic grading of submissions."""

from datetime import datetime, timezone
from typing import Dict, Any

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.submission import Submission, SubmissionStatus
from app.models.question import Question, QuestionType
from app.models.learning_record import KnowledgeMastery, LearningRecord, LearningAction


async def grade_submission(
    submission: Submission,
    question: Question,
    db: AsyncSession,
) -> Dict[str, Any]:
    """Grade a submission and update related records."""
    # Determine grading method based on question type
    if question.question_type in (
        QuestionType.SINGLE_CHOICE,
        QuestionType.MULTIPLE_CHOICE,
        QuestionType.TRUE_FALSE,
        QuestionType.FILL_BLANK,
    ):
        # Objective questions: exact match grading
        result = _grade_objective(submission, question)
    else:
        # Subjective questions: AI grading
        result = await _grade_subjective_ai(submission, question)

    # Update submission
    submission.status = SubmissionStatus.GRADED
    submission.score = result["score"]
    submission.is_correct = result["is_correct"]
    submission.feedback = result.get("feedback", "")
    submission.grading_details = result.get("grading_details")
    submission.graded_at = datetime.now(timezone.utc)
    submission.graded_by_ai = True

    # Update question stats
    await _update_question_stats(question, db)

    # Update knowledge mastery
    await _update_knowledge_mastery(
        student_id=submission.student_id,
        question=question,
        is_correct=submission.is_correct,
        db=db,
    )

    # Create learning record
    learning_record = LearningRecord(
        student_id=submission.student_id,
        action=LearningAction.ANSWERED_QUESTION,
        subject=question.subject,
        knowledge_points=question.knowledge_points,
        question_id=question.id,
        submission_id=submission.id,
        score=submission.score,
        is_correct=submission.is_correct,
        time_spent_seconds=submission.time_spent_seconds,
    )
    db.add(learning_record)

    return {
        "submission_id": str(submission.id),
        "score": result["score"],
        "max_score": question.score,
        "is_correct": result["is_correct"],
        "feedback": result.get("feedback", ""),
        "grading_details": result.get("grading_details"),
    }


def _grade_objective(submission: Submission, question: Question) -> Dict[str, Any]:
    """Grade objective questions by answer matching.

    - SINGLE_CHOICE / TRUE_FALSE / FILL_BLANK: exact match (case-insensitive, trimmed)
    - MULTIPLE_CHOICE: set comparison (order-independent)
    """
    student_answer = submission.student_answer.strip().lower()
    correct_answer = question.answer.strip().lower()

    if question.question_type == QuestionType.MULTIPLE_CHOICE:
        # Order-independent comparison for multiple choice
        student_set = {a.strip() for a in student_answer.split(",") if a.strip()}
        correct_set = {a.strip() for a in correct_answer.split(",") if a.strip()}
        is_correct = student_set == correct_set
    else:
        is_correct = student_answer == correct_answer

    return {
        "score": question.score if is_correct else 0,
        "is_correct": is_correct,
        "feedback": "回答正确！" if is_correct else f"回答错误。正确答案是：{question.answer}",
        "grading_details": {
            "method": "exact_match",
            "student_answer": submission.student_answer,
            "correct_answer": question.answer,
        },
    }


async def _grade_subjective_ai(submission: Submission, question: Question) -> Dict[str, Any]:
    """Grade subjective questions using AI."""
    from app.services.ai_service import grade_answer_ai

    try:
        result = await grade_answer_ai(
            question_content=question.content,
            correct_answer=question.answer,
            student_answer=submission.student_answer,
            question_type=question.question_type.value,
            max_score=question.score,
        )
        return result
    except Exception:
        # Fallback: mark as pending review
        submission.status = SubmissionStatus.REVIEWING
        return {
            "score": 0,
            "is_correct": False,
            "feedback": "AI批改失败，等待教师手动批改。",
            "grading_details": {"method": "pending_review"},
        }


async def _update_question_stats(question: Question, db: AsyncSession):
    """Update question usage statistics."""
    from sqlalchemy import select, func

    result = await db.execute(
        select(
            func.count(),
            func.count().filter(Submission.is_correct == True),
        ).where(Submission.question_id == question.id)
    )
    total, correct = result.one()

    question.usage_count = total
    question.correct_rate = correct / total if total > 0 else None


async def _update_knowledge_mastery(
    student_id: str,
    question: Question,
    is_correct: bool,
    db: AsyncSession,
):
    """Update knowledge mastery for each knowledge point."""
    if not question.knowledge_points:
        return

    for kp in question.knowledge_points:
        result = await db.execute(
            select(KnowledgeMastery).where(
                KnowledgeMastery.student_id == student_id,
                KnowledgeMastery.subject == question.subject,
                KnowledgeMastery.knowledge_point == kp,
            )
        )
        mastery = result.scalar_one_or_none()

        if not mastery:
            mastery = KnowledgeMastery(
                student_id=student_id,
                subject=question.subject,
                knowledge_point=kp,
            )
            db.add(mastery)

        mastery.total_attempts += 1
        if is_correct:
            mastery.correct_attempts += 1
            mastery.consecutive_correct += 1
            mastery.consecutive_wrong = 0
        else:
            mastery.consecutive_wrong += 1
            mastery.consecutive_correct = 0

        mastery.correct_rate = (
            mastery.correct_attempts / mastery.total_attempts
            if mastery.total_attempts > 0
            else 0
        )

        # Calculate mastery level (weighted by recent performance)
        recent = list(mastery.recent_results or [])
        recent.append(is_correct)
        if len(recent) > 10:
            recent = recent[-10:]
        mastery.recent_results = recent

        recent_correct = sum(1 for r in recent if r)
        mastery.mastery_level = (
            mastery.correct_rate * 0.4 + (recent_correct / len(recent)) * 0.6
        )

        # Determine if review is needed
        mastery.needs_review = (
            mastery.mastery_level < 0.6
            or mastery.consecutive_wrong >= 3
        )

        # Recommend difficulty
        if mastery.mastery_level >= 0.8:
            mastery.recommended_difficulty = "hard"
        elif mastery.mastery_level >= 0.6:
            mastery.recommended_difficulty = "medium"
        else:
            mastery.recommended_difficulty = "easy"

        mastery.last_practiced_at = datetime.now(timezone.utc)
