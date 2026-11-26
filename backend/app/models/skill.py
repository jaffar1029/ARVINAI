"""
Skill models for user skills and proficiency tracking.
"""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.user import User


class UserSkill(Base):
    """User skill proficiency model."""

    __tablename__ = "user_skills"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    skill_name: Mapped[str] = mapped_column(String(255), index=True)
    proficiency_level: Mapped[int] = mapped_column(default=0)  # 0-100
    source: Mapped[str | None] = mapped_column(
        String(50), nullable=True
    )  # resume, manual, assessment
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # Relationships
    user: Mapped["User"] = relationship(back_populates="skills")

    # Constraints
    __table_args__ = (
        UniqueConstraint("user_id", "skill_name", name="unique_user_skill"),
    )

    def __repr__(self):
        return (
            f"<UserSkill(user_id={self.user_id}, skill='{self.skill_name}', "
            f"level={self.proficiency_level})>"
        )
