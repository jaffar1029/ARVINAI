"""
Learning path and roadmap models.
"""

from datetime import datetime
from typing import TYPE_CHECKING, Any, Optional

from sqlalchemy import JSON, Boolean, DateTime, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.playlist import SkillPlaylist
    from app.models.user import User


class LearningPath(Base):
    """User's personalized learning path model."""

    __tablename__ = "learning_paths"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    target_role: Mapped[str] = mapped_column(String(255))
    status: Mapped[str] = mapped_column(
        String(50), default="active"
    )  # active, completed, paused
    overall_progress: Mapped[float] = mapped_column(Numeric(5, 2), default=0.0)  # 0-100
    roadmap: Mapped[Any | None] = mapped_column(
        JSON, nullable=True
    )  # Structured learning roadmap
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # Relationships
    user: Mapped["User"] = relationship(back_populates="learning_paths")
    milestones: Mapped[list["Milestone"]] = relationship(
        back_populates="learning_path", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return (
            f"<LearningPath(id={self.id}, user_id={self.user_id}, "
            f"role='{self.target_role}')>"
        )


class Milestone(Base):
    """Learning path milestone model."""

    __tablename__ = "milestones"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    learning_path_id: Mapped[int] = mapped_column(
        ForeignKey("learning_paths.id", ondelete="CASCADE")
    )
    skill_name: Mapped[str] = mapped_column(String(255))
    title: Mapped[str] = mapped_column(String(500))
    description: Mapped[str | None] = mapped_column(String(2000), nullable=True)
    order_index: Mapped[int] = mapped_column(Integer)
    estimated_hours: Mapped[int | None] = mapped_column(Integer, nullable=True)
    status: Mapped[str] = mapped_column(
        String(50), default="pending"
    )  # pending, in_progress, completed
    completed: Mapped[bool] = mapped_column(Boolean, default=False)
    resources: Mapped[Any | None] = mapped_column(
        JSON, nullable=True
    )  # List of resource IDs
    playlist_id: Mapped[int | None] = mapped_column(
        ForeignKey("skill_playlists.id"), nullable=True
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    # Relationships
    learning_path: Mapped["LearningPath"] = relationship(back_populates="milestones")
    playlist: Mapped[Optional["SkillPlaylist"]] = relationship("SkillPlaylist")

    def __repr__(self):
        return (
            f"<Milestone(id={self.id}, skill='{self.skill_name}', "
            f"order={self.order_index})>"
        )


class LearningResource(Base):
    """Learning resource model."""

    __tablename__ = "learning_resources"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(500))
    type: Mapped[str] = mapped_column(
        String(50)
    )  # video, article, course, book, tutorial
    provider: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )  # YouTube, freeCodeCamp, etc.
    url: Mapped[str] = mapped_column(String(1000))
    duration_hours: Mapped[float | None] = mapped_column(Numeric(6, 2), nullable=True)
    difficulty_level: Mapped[str | None] = mapped_column(
        String(20), nullable=True
    )  # beginner, intermediate, advanced
    skills: Mapped[Any | None] = mapped_column(
        JSON, nullable=True
    )  # List of skill names
    rating: Mapped[float | None] = mapped_column(Numeric(3, 2), nullable=True)
    is_free: Mapped[bool] = mapped_column(Boolean, default=True)
    description: Mapped[str | None] = mapped_column(String(2000), nullable=True)
    thumbnail_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    def __repr__(self):
        return (
            f"<LearningResource(id={self.id}, title='{self.title}', "
            f"type='{self.type}')>"
        )
