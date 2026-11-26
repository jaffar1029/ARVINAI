"""
Pydantic schemas for playlists and video progress.
"""

from datetime import datetime

from pydantic import BaseModel, Field


class VideoItem(BaseModel):
    """Individual video in playlist."""

    video_id: str
    title: str
    channel_name: str
    duration_seconds: int
    thumbnail_url: str
    url: str
    view_count: int | None = None
    published_at: str | None = None
    description: str | None = None


class PlaylistBase(BaseModel):
    """Base playlist schema."""

    skill_name: str
    videos: list[VideoItem]
    difficulty_level: str  # beginner, intermediate, advanced
    description: str | None = None


class PlaylistCreate(PlaylistBase):
    """Create playlist schema."""

    pass


class PlaylistResponse(PlaylistBase):
    """Playlist response schema."""

    id: int
    total_duration_minutes: int | None
    video_count: int
    last_updated: datetime
    created_at: datetime

    class Config:
        from_attributes = True


class VideoProgressUpdate(BaseModel):
    """Update video progress schema."""

    video_id: str
    skill_name: str
    watched_seconds: int = Field(ge=0)
    total_seconds: int = Field(gt=0)
    completed: bool = False
    notes: str | None = None
    playback_speed: str | None = "1.0"


class VideoProgressResponse(BaseModel):
    """Video progress response schema."""

    id: int
    user_id: int
    video_id: str
    skill_name: str
    watched_seconds: int
    total_seconds: int
    completed: bool
    progress_percentage: float
    notes: str | None
    playback_speed: str
    last_watched: datetime
    created_at: datetime

    class Config:
        from_attributes = True


class PlaylistProgressSummary(BaseModel):
    """Playlist progress summary."""

    skill_name: str
    playlist_id: int
    total_videos: int
    videos_watched: int
    videos_completed: int
    total_watch_time_minutes: int
    completion_percentage: float


class StreakResponse(BaseModel):
    """User streak response schema."""

    user_id: int
    current_streak: int
    longest_streak: int
    last_activity_date: datetime | None
    total_watch_time_minutes: int
    badges: list[dict]

    class Config:
        from_attributes = True


class BadgeAward(BaseModel):
    """Badge award notification."""

    badge_id: str
    badge_name: str
    badge_icon: str
    description: str
    earned_at: datetime
