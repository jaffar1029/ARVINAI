"""
Learning module and resource models.
"""

from datetime import datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Float,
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
    from app.models.learning_path import LearningPath


class SkillResource(Base):
    """
    A curated learning resource (video, article, etc.) for a specific skill.
    Independent of any user or roadmap.
    """
    __tablename__ = "skill_resources"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    skill_name: Mapped[str] = mapped_column(String(255), index=True)
    resource_type: Mapped[str] = mapped_column(String(50))  # 'video', 'article', 'pdf', 'doc', 'website'
    provider: Mapped[str] = mapped_column(String(50))  # 'youtube', 'web', 'medium', etc.
    provider_id: Mapped[str | None] = mapped_column(String(255), nullable=True)  # YouTube Video ID or URL hash
    title: Mapped[str] = mapped_column(String(500))
    url: Mapped[str] = mapped_column(String(1000))
    duration_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    views: Mapped[int | None] = mapped_column(Integer, default=0)
    published_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    thumbnail_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    transcript: Mapped[str | None] = mapped_column(Text, nullable=True)
    score: Mapped[float] = mapped_column(Float, default=0.0)  # Calculated quality score
    metadata_json: Mapped[Any | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint('provider', 'provider_id', name='unique_provider_resource'),
    )


class LearningModule(Base):
    """
    A structured learning unit (e.g., "Week 1: Python Basics") assigned to a user.
    Contains ordered items (videos, readings) and a quiz.
    """
    __tablename__ = "learning_modules"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    roadmap_id: Mapped[int] = mapped_column(ForeignKey("learning_paths.id", ondelete="CASCADE"))
    step_number: Mapped[int] = mapped_column(Integer)  # 1, 2, 3...
    title: Mapped[str] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    estimated_duration_minutes: Mapped[int] = mapped_column(Integer, default=0)
    is_locked: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    # Relationships
    items: Mapped[list["LearningModuleItem"]] = relationship(
        back_populates="module", cascade="all, delete-orphan", order_by="LearningModuleItem.order_index"
    )
    progress: Mapped[list["UserLearningProgress"]] = relationship(
        back_populates="module", cascade="all, delete-orphan"
    )


class LearningModuleItem(Base):
    """
    An individual item within a module (e.g., a specific video).
    Links a generic SkillResource to a specific Module.
    """
    __tablename__ = "learning_module_items"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    module_id: Mapped[int] = mapped_column(ForeignKey("learning_modules.id", ondelete="CASCADE"))
    resource_id: Mapped[int] = mapped_column(ForeignKey("skill_resources.id"))
    order_index: Mapped[int] = mapped_column(Integer)
    is_required: Mapped[bool] = mapped_column(Boolean, default=True)
    
    # Relationships
    module: Mapped["LearningModule"] = relationship(back_populates="items")
    resource: Mapped["SkillResource"] = relationship()


class UserLearningProgress(Base):
    """
    Tracks user progress on a specific module item.
    """
    __tablename__ = "user_learning_progress"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    module_id: Mapped[int] = mapped_column(ForeignKey("learning_modules.id", ondelete="CASCADE"))
    item_id: Mapped[int | None] = mapped_column(ForeignKey("learning_module_items.id", ondelete="CASCADE"), nullable=True)
    
    # Progress data
    watched_seconds: Mapped[int] = mapped_column(Integer, default=0)
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False)
    quiz_passed: Mapped[bool] = mapped_column(Boolean, default=False)
    quiz_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    last_updated: Mapped[datetime] = mapped_column(default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    module: Mapped["LearningModule"] = relationship(back_populates="progress")
    item: Mapped["LearningModuleItem"] = relationship()

    __table_args__ = (
        UniqueConstraint('user_id', 'item_id', name='unique_user_item_progress'),
    )
