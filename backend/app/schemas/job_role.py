"""
Pydantic schemas for job roles.
"""

from pydantic import BaseModel


class RequiredSkill(BaseModel):
    """Required skill for job role."""

    skill: str
    importance: str  # Critical, Important, Nice-to-have
    min_level: int  # Minimum proficiency level 0-100


class JobRoleBase(BaseModel):
    """Base job role schema."""

    role_name: str
    category: str
    description: str | None = None
    required_skills: list[RequiredSkill]
    average_salary: str | None = None
    job_growth: str | None = None


class JobRoleCreate(JobRoleBase):
    """Create job role schema."""

    pass


class JobRoleResponse(JobRoleBase):
    """Job role response schema."""

    id: int

    class Config:
        from_attributes = True


class JobRoleList(BaseModel):
    """Job role list item."""

    id: int
    role_name: str
    category: str
    description: str | None
    skill_count: int


class JobRoleSearchRequest(BaseModel):
    """Job role search request."""

    query: str | None = None
    category: str | None = None
    skills: list[str] | None = None
