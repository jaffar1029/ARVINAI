"""
Assessment and quiz models.
"""

from datetime import datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import JSON, Boolean, DateTime, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.user import User


class Assessment(Base):
    """Assessment template model."""

    __tablename__ = "assessments"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    skill_name: Mapped[str] = mapped_column(String(255), index=True)
    difficulty_level: Mapped[str] = mapped_column(
        String(20)
    )  # beginner, intermediate, advanced
    questions: Mapped[Any] = mapped_column(JSON)  # List of question objects
    total_points: Mapped[int] = mapped_column(Integer, default=100)
    passing_score: Mapped[int] = mapped_column(Integer, default=60)
    time_limit_minutes: Mapped[int] = mapped_column(Integer, default=15)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    # Relationships
    attempts: Mapped[list["AssessmentAttempt"]] = relationship(
        back_populates="assessment"
    )

    def __repr__(self):
        return (
            f"<Assessment(id={self.id}, skill='{self.skill_name}', "
            f"level='{self.difficulty_level}')>"
        )


class AssessmentAttempt(Base):
    """User's assessment attempt model."""

    __tablename__ = "assessment_attempts"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    assessment_id: Mapped[int] = mapped_column(ForeignKey("assessments.id"))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    answers: Mapped[Any] = mapped_column(JSON)  # User's answers
    score: Mapped[float] = mapped_column(Numeric(5, 2))  # 0-100
    passed: Mapped[bool] = mapped_column(Boolean, default=False)
    time_taken_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    started_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    # Relationships
    assessment: Mapped["Assessment"] = relationship(back_populates="attempts")
    user: Mapped["User"] = relationship(back_populates="assessment_attempts")

    def __repr__(self):
        return (
            f"<AssessmentAttempt(id={self.id}, user_id={self.user_id}, "
            f"score={self.score})>"
        )
