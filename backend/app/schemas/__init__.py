"""
Initialize schemas package and export all schemas.
"""

from app.schemas.assessment import (
    AssessmentCreate,
    AssessmentPublic,
    AssessmentResponse,
    AssessmentResult,
    AssessmentStart,
    AssessmentSubmission,
    GenerateQuizRequest,
    Question,
)
from app.schemas.auth import (
    Token,
    TokenData,
    UserLogin,
    UserProfile,
    UserRegister,
    UserUpdate,
)
from app.schemas.job_role import (
    JobRoleCreate,
    JobRoleList,
    JobRoleResponse,
    JobRoleSearchRequest,
)
from app.schemas.playlist import (
    BadgeAward,
    PlaylistCreate,
    PlaylistProgressSummary,
    PlaylistResponse,
    StreakResponse,
    VideoItem,
    VideoProgressResponse,
    VideoProgressUpdate,
)
from app.schemas.roadmap import (
    LearningPathCreate,
    LearningPathResponse,
    LearningPathUpdate,
    MilestoneCreate,
    MilestoneResponse,
    MilestoneUpdate,
    ResourceResponse,
    RoadmapRequest,
    RoadmapResponse,
)
from app.schemas.skill import (
    ResumeUploadResponse,
    SkillCreate,
    SkillGapAnalysis,
    SkillGapItem,
    SkillResponse,
    SkillUpdate,
)

__all__ = [
    # Auth
    "UserRegister",
    "UserLogin",
    "Token",
    "TokenData",
    "UserProfile",
    "UserUpdate",
    # Skills
    "SkillCreate",
    "SkillUpdate",
    "SkillResponse",
    "SkillGapAnalysis",
    "SkillGapItem",
    "ResumeUploadResponse",
    # Roadmap
    "ResourceResponse",
    "MilestoneResponse",
    "MilestoneCreate",
    "MilestoneUpdate",
    "LearningPathResponse",
    "LearningPathCreate",
    "LearningPathUpdate",
    "RoadmapRequest",
    "RoadmapResponse",
    # Playlists
    "PlaylistResponse",
    "PlaylistCreate",
    "VideoProgressUpdate",
    "VideoProgressResponse",
    "PlaylistProgressSummary",
    "StreakResponse",
    "BadgeAward",
    "VideoItem",
    # Assessments
    "AssessmentResponse",
    "AssessmentCreate",
    "AssessmentPublic",
    "AssessmentStart",
    "AssessmentSubmission",
    "AssessmentResult",
    "GenerateQuizRequest",
    "Question",
    # Job Roles
    "JobRoleResponse",
    "JobRoleList",
    "JobRoleCreate",
    "JobRoleSearchRequest",
]
