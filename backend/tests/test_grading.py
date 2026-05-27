"""Tests for grading service."""

import pytest
from app.services.grading_service import _grade_objective
from app.models.submission import Submission
from app.models.question import Question, QuestionType, Subject, Difficulty


class TestObjectiveGrading:
    """Tests for objective question grading."""

    def _create_mock_question(self, q_type: QuestionType, answer: str, score: float = 1.0):
        """Helper to create a mock question."""
        return Question(
            subject=Subject.MATH,
            question_type=q_type,
            difficulty=Difficulty.EASY,
            grade="grade_7",
            content="Test question",
            answer=answer,
            score=score,
        )

    def _create_mock_submission(self, answer: str):
        """Helper to create a mock submission."""
        submission = Submission()
        submission.student_answer = answer
        return submission

    def test_single_choice_correct(self):
        """Test correct single choice answer."""
        question = self._create_mock_question(QuestionType.SINGLE_CHOICE, "B")
        submission = self._create_mock_submission("B")
        result = _grade_objective(submission, question)
        assert result["is_correct"] is True
        assert result["score"] == 1.0

    def test_single_choice_wrong(self):
        """Test wrong single choice answer."""
        question = self._create_mock_question(QuestionType.SINGLE_CHOICE, "B")
        submission = self._create_mock_submission("C")
        result = _grade_objective(submission, question)
        assert result["is_correct"] is False
        assert result["score"] == 0

    def test_true_false_correct(self):
        """Test correct true/false answer."""
        question = self._create_mock_question(QuestionType.TRUE_FALSE, "True")
        submission = self._create_mock_submission("True")
        result = _grade_objective(submission, question)
        assert result["is_correct"] is True

    def test_case_insensitive_matching(self):
        """Test case-insensitive answer matching."""
        question = self._create_mock_question(QuestionType.FILL_BLANK, "PARIS")
        submission = self._create_mock_submission("paris")
        result = _grade_objective(submission, question)
        assert result["is_correct"] is True

    def test_whitespace_handling(self):
        """Test whitespace trimming in answers."""
        question = self._create_mock_question(QuestionType.FILL_BLANK, "42")
        submission = self._create_mock_submission("  42  ")
        result = _grade_objective(submission, question)
        assert result["is_correct"] is True

    def test_multiple_choice_order_independent(self):
        """Test multiple choice grading is order-independent."""
        question = self._create_mock_question(QuestionType.MULTIPLE_CHOICE, "A,B,C")
        submission = self._create_mock_submission("C,A,B")
        result = _grade_objective(submission, question)
        assert result["is_correct"] is True
        assert result["score"] == 1.0

    def test_multiple_choice_partial_wrong(self):
        """Test multiple choice with missing answer."""
        question = self._create_mock_question(QuestionType.MULTIPLE_CHOICE, "A,B,C")
        submission = self._create_mock_submission("A,B")
        result = _grade_objective(submission, question)
        assert result["is_correct"] is False
        assert result["score"] == 0
