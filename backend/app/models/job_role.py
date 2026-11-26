"""
Job role model with required skills.
"""

from typing import Any

from sqlalchemy import JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class JobRole(Base):
    """Job role with required skills model."""

    __tablename__ = "job_roles"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    role_name: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    category: Mapped[str | None] = mapped_column(String(100), index=True, nullable=True)
    description: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    required_skills: Mapped[Any] = mapped_column(JSON)  # List of skill objects
    average_salary: Mapped[str | None] = mapped_column(String(50), nullable=True)
    job_growth: Mapped[str | None] = mapped_column(String(50), nullable=True)

    def __repr__(self):
        return (
            f"<JobRole(id={self.id}, role='{self.role_name}', "
            f"category='{self.category}')>"
        )
