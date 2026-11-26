"""
YouTube playlist and video progress models.
"""

from datetime import datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.user import User


class SkillPlaylist(Base):
    """Curated YouTube playlist for a skill."""

    __tablename__ = "skill_playlists"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    skill_name: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    videos: Mapped[Any] = mapped_column(JSON)  # List of video objects
    total_duration_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    difficulty_level: Mapped[str | None] = mapped_column(
        String(20), nullable=True
    )  # beginner, intermediate, advanced
    video_count: Mapped[int] = mapped_column(Integer, default=0)
    description: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    last_updated: Mapped[datetime] = mapped_column(
        default=datetime.utcnow, onupdate=datetime.utcnow
    )
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    def __repr__(self):
        return (
            f"<SkillPlaylist(id={self.id}, skill='{self.skill_name}', "
            f"videos={self.video_count})>"
        )


class UserVideoProgress(Base):
    """User's video watch progress model."""

    __tablename__ = "user_video_progress"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    video_id: Mapped[str] = mapped_column(String(255), index=True)
    skill_name: Mapped[str] = mapped_column(String(255), index=True)
    watched_seconds: Mapped[int] = mapped_column(Integer, default=0)
    total_seconds: Mapped[int] = mapped_column(Integer)
    completed: Mapped[bool] = mapped_column(Boolean, default=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    playback_speed: Mapped[str] = mapped_column(String(10), default="1.0")
    last_watched: Mapped[datetime] = mapped_column(
        default=datetime.utcnow, onupdate=datetime.utcnow
    )
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    # Relationships
    user: Mapped["User"] = relationship(back_populates="video_progress")

    # Constraints
    __table_args__ = (
        UniqueConstraint("user_id", "video_id", name="unique_user_video"),
    )

    @property
    def progress_percentage(self) -> float:
        """Calculate watch progress percentage."""
        if self.total_seconds == 0:
            return 0.0
        return (self.watched_seconds / self.total_seconds) * 100

    def __repr__(self):
        return (
            f"<UserVideoProgress(user_id={self.user_id}, video_id='{self.video_id}', "
            f"progress={self.progress_percentage:.1f}%)>"
        )


class UserStreak(Base):
    """User's learning streak tracking."""

    __tablename__ = "user_streaks"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), unique=True
    )
    current_streak: Mapped[int] = mapped_column(Integer, default=0)
    longest_streak: Mapped[int] = mapped_column(Integer, default=0)
    last_activity_date: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    total_watch_time_minutes: Mapped[int] = mapped_column(Integer, default=0)
    badges: Mapped[Any | None] = mapped_column(
        JSON, default=list
    )  # List of earned badges
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        default=datetime.utcnow, onupdate=datetime.utcnow
    )

    def __repr__(self):
        return f"<UserStreak(user_id={self.user_id}, streak={self.current_streak})>"
