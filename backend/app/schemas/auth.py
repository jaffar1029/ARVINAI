"""
Pydantic schemas for authentication.
"""

from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class UserRegister(BaseModel):
    """User registration schema."""

    email: EmailStr
    password: str = Field(..., min_length=8, max_length=100)
    full_name: str = Field(..., min_length=2, max_length=255)
    target_role: str | None = None


class UserLogin(BaseModel):
    """User login schema."""

    email: EmailStr
    password: str


class UserProfile(BaseModel):
    """User profile response schema."""

    id: int
    email: str
    full_name: str | None
    target_role: str | None
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    """JWT token response schema."""

    access_token: str
    token_type: str = "bearer"
    user: UserProfile | None = None


class TokenData(BaseModel):
    """Token payload schema."""

    user_id: int
    email: str


class UserUpdate(BaseModel):
    """User profile update schema."""

    full_name: str | None = None
    target_role: str | None = None
