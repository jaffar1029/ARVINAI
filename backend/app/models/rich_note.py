"""
Rich Note model for storing TipTap JSON content.
"""

import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, String, Index, Integer, JSON
from sqlalchemy.orm import relationship

from app.database import Base


class RichNote(Base):
    """
    Rich text note associated with a video and user.
    Stores content in TipTap JSON format.
    """
    __tablename__ = "rich_notes"

    # Using String for UUID to be compatible with SQLite
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    
    # User ID is Integer in User model
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    video_id = Column(String, nullable=False)  # YouTube video ID or internal ID
    
    # Generic JSON type works with SQLite (as text) and Postgres (as JSON)
    content = Column(JSON, nullable=False, default=dict)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", backref="rich_notes")

    # Indexes for faster lookups
    __table_args__ = (
        Index("ix_rich_notes_user_video", "user_id", "video_id"),
    )

    def __repr__(self):
        return f"<RichNote id={self.id} video_id={self.video_id}>"
