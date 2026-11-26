"""
Pydantic schemas for skills.
"""

from datetime import datetime

from pydantic import BaseModel, Field


class SkillBase(BaseModel):
    """Base skill schema."""

    skill_name: str = Field(..., min_length=1, max_length=255)
    proficiency_level: int = Field(default=0, ge=0, le=100)
    source: str | None = None


class SkillCreate(SkillBase):
    """Create skill schema."""

    pass


class SkillUpdate(BaseModel):
    """Update skill schema."""

    proficiency_level: int = Field(..., ge=0, le=100)


class SkillResponse(SkillBase):
    """Skill response schema."""

    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SkillGapItem(BaseModel):
    """Skill gap analysis item."""

    skill_name: str
    current_level: int
    required_level: int
    gap: int
    importance: str  # Critical, Important, Nice-to-have
    priority: int  # 1-5


class SkillGapAnalysis(BaseModel):
    """Complete skill gap analysis."""

    target_role: str
    role_readiness_score: float  # 0-100
    total_skills_required: int
    skills_met: int
    skills_gaps: list[SkillGapItem]
    recommended_learning_order: list[str]


class ResumeUploadResponse(BaseModel):
    """Resume upload and parsing response."""

    extracted_skills: list[str]
    resume_text: str
    skill_count: int
