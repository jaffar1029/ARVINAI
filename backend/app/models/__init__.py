"""
Initialize models package and export all models.
"""

from app.models.assessment import Assessment, AssessmentAttempt
from app.models.job_role import JobRole
from app.models.learning_path import LearningPath, LearningResource, Milestone
from app.models.playlist import SkillPlaylist, UserStreak, UserVideoProgress
from app.models.rich_note import RichNote
from app.models.skill import UserSkill
from app.models.user import User

__all__ = [
    "User",
    "UserSkill",
    "JobRole",
    "LearningPath",
    "Milestone",
    "LearningResource",
    "Assessment",
    "AssessmentAttempt",
    "SkillPlaylist",
    "UserVideoProgress",
    "UserStreak",
    "RichNote",
]
