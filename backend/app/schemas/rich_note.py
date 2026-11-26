"""
Pydantic schemas for Rich Notes.
"""

from datetime import datetime
from typing import Any, Dict, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class RichNoteBase(BaseModel):
    """Base schema for Rich Note."""
    video_id: str
    content: Dict[str, Any] = Field(default_factory=lambda: {"type": "doc", "content": []})


class RichNoteCreate(RichNoteBase):
    """Schema for creating a new note."""
    pass


class RichNoteUpdate(BaseModel):
    """Schema for updating an existing note."""
    content: Dict[str, Any]


class RichNoteResponse(RichNoteBase):
    """Schema for returning a note."""
    id: str
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ImageUploadResponse(BaseModel):
    """Schema for image upload response."""
    url: str
    filename: str

