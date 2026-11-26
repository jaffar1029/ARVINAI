"""
Pydantic schemas for learning paths and roadmaps.
"""

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel


class ResourceBase(BaseModel):
    """Base learning resource schema."""

    title: str
    type: str  # video, article, course, book, tutorial
    provider: str | None = None
    url: str
    duration_hours: Decimal | None = None
    difficulty_level: str | None = None
    skills: list[str]
    rating: Decimal | None = None
    is_free: bool = True
    description: str | None = None
    thumbnail_url: str | None = None


class ResourceResponse(ResourceBase):
    """Learning resource response schema."""

    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class MilestoneBase(BaseModel):
    """Base milestone schema."""

    skill_name: str
    title: str
    description: str | None = None
    order_index: int
    estimated_hours: int | None = None
    resources: list[dict] | None = None


class MilestoneCreate(MilestoneBase):
    """Create milestone schema."""

    learning_path_id: int


class MilestoneUpdate(BaseModel):
    """Update milestone schema."""

    status: str | None = None
    completed: bool | None = None


class SkillPlaylistResponse(BaseModel):
    """Skill playlist response schema."""

    id: int
    skill_name: str
    videos: list[dict]
    total_duration_minutes: int | None = None
    difficulty_level: str | None = None
    video_count: int
    description: str | None = None

    class Config:
        from_attributes = True


class MilestoneResponse(MilestoneBase):
    """Milestone response schema."""

    id: int
    learning_path_id: int
    status: str
    completed: bool
    playlist_id: int | None = None
    playlist: SkillPlaylistResponse | None = None
    completed_at: datetime | None = None
    created_at: datetime

    class Config:
        from_attributes = True


class LearningPathCreate(BaseModel):
    """Create learning path schema."""

    target_role: str


class LearningPathUpdate(BaseModel):
    """Update learning path schema."""

    status: str | None = None
    overall_progress: Decimal | None = None


class LearningPathResponse(BaseModel):
    """Learning path response schema."""

    id: int
    user_id: int
    target_role: str
    status: str
    overall_progress: Decimal
    roadmap: dict | None = None
    created_at: datetime
    updated_at: datetime
    milestones: list[MilestoneResponse] = []

    class Config:
        from_attributes = True


class RoadmapRequest(BaseModel):
    """Generate roadmap request schema."""

    target_role: str
    current_skills: list[dict] | None = None  # List of {skill_name, proficiency_level}
    missing_skills: list[str] | None = None # Explicit list of missing skills from gap analysis
    time_commitment_hours_per_week: int | None = 10
    force_regenerate: bool = False # Force new roadmap generation


class RoadmapWeek(BaseModel):
    """Weekly roadmap item."""

    week_number: int
    skills_to_learn: list[str]
    milestones: list[str]
    estimated_hours: int
    resources: list[dict]


class RoadmapResponse(BaseModel):
    """Complete roadmap response."""

    learning_path_id: int
    target_role: str
    total_weeks: int
    total_estimated_hours: int
    skill_sequence: list[str]
    weekly_plan: list[RoadmapWeek]
    milestones: list[MilestoneResponse]
