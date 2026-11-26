"""
Initialize API package and export routers.
"""

from app.api import assessments, auth, learning_paths, skills, learning_modules, websockets, gap_analysis, chat

__all__ = ["auth", "skills", "learning_paths", "assessments", "learning_modules", "websockets", "gap_analysis", "chat"]
