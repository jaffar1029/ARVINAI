"""
Pydantic schemas for assessments and quizzes.
"""

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field


class QuestionOption(BaseModel):
    """Quiz question option."""

    option_id: str
    text: str
    is_correct: bool


class Question(BaseModel):
    """Quiz question schema."""

    question_id: str
    question_text: str
    options: list[QuestionOption]
    explanation: str | None = None
    points: int = 10


class AssessmentBase(BaseModel):
    """Base assessment schema."""

    skill_name: str
    difficulty_level: str  # beginner, intermediate, advanced
    questions: list[Question]
    total_points: int = 100
    passing_score: int = 60
    time_limit_minutes: int = 15


class AssessmentCreate(AssessmentBase):
    """Create assessment schema."""

    pass


class AssessmentResponse(AssessmentBase):
    """Assessment response schema (without answers)."""

    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class AssessmentPublic(BaseModel):
    """Public assessment schema (questions without correct answers)."""

    id: int
    skill_name: str
    difficulty_level: str
    total_points: int
    passing_score: int
    time_limit_minutes: int
    question_count: int
    created_at: datetime


class QuestionPublic(BaseModel):
    """Public question schema (without correct answer)."""

    question_id: str
    question_text: str
    options: list[dict]  # Without is_correct field


class AssessmentStart(BaseModel):
    """Start assessment response."""

    assessment_id: int
    attempt_id: int
    questions: list[QuestionPublic]
    time_limit_minutes: int
    started_at: datetime


class AnswerSubmission(BaseModel):
    """User's answer submission."""

    question_id: str
    selected_option_id: str


class AssessmentSubmission(BaseModel):
    """Complete assessment submission."""

    assessment_id: int
    attempt_id: int
    answers: list[AnswerSubmission]


class QuestionResult(BaseModel):
    """Individual question result."""

    question_id: str
    question_text: str
    selected_option: str
    correct_option: str
    is_correct: bool
    points_earned: int
    explanation: str | None


class AssessmentResult(BaseModel):
    """Assessment result schema."""

    attempt_id: int
    assessment_id: int
    skill_name: str
    score: Decimal
    passed: bool
    time_taken_seconds: int
    total_questions: int
    correct_answers: int
    question_results: list[QuestionResult]
    completed_at: datetime


class AssessmentAttemptResponse(BaseModel):
    """Assessment attempt response schema."""

    id: int
    assessment_id: int
    user_id: int
    score: Decimal
    passed: bool
    time_taken_seconds: int | None
    started_at: datetime
    completed_at: datetime | None

    class Config:
        from_attributes = True


class GenerateQuizRequest(BaseModel):
    """Generate quiz request schema."""

    skill_name: str
    difficulty_level: str = Field(
        default="beginner", pattern="^(beginner|intermediate|advanced)$"
    )
    question_count: int = Field(default=10, ge=5, le=20)
