"""
Skills management API endpoints.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.skill import UserSkill
from app.models.user import User
from app.schemas.skill import SkillCreate, SkillResponse, SkillUpdate
from app.services.skill_extractor import SkillExtractorService
from app.utils.auth_utils import get_current_user
from app.utils.logger import logger

router = APIRouter(prefix="/skills", tags=["Skills"])
skill_extractor = SkillExtractorService()


@router.get("/", response_model=list[SkillResponse])
async def get_user_skills(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    """Get all skills for the current user."""
    stmt = select(UserSkill).where(UserSkill.user_id == current_user.id)
    result = db.execute(stmt)
    skills = result.scalars().all()
    return skills


@router.post("/", response_model=SkillResponse, status_code=status.HTTP_201_CREATED)
async def create_skill(
    skill_data: SkillCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    """Add a new skill for the user."""
    # Check if skill already exists
    stmt = select(UserSkill).where(
        UserSkill.user_id == current_user.id,
        UserSkill.skill_name == skill_data.skill_name,
    )
    existing_skill = db.execute(stmt).scalar_one_or_none()

    if existing_skill:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Skill '{skill_data.skill_name}' already exists",
        )

    new_skill = UserSkill(
        user_id=current_user.id,
        skill_name=skill_data.skill_name,
        proficiency_level=skill_data.proficiency_level,
        source=skill_data.source or "manual",
    )

    db.add(new_skill)
    db.commit()
    db.refresh(new_skill)
    return new_skill


@router.put("/{skill_id}", response_model=SkillResponse)
async def update_skill(
    skill_id: int,
    skill_data: SkillUpdate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    """Update a skill's proficiency level."""
    stmt = select(UserSkill).where(
        UserSkill.id == skill_id, UserSkill.user_id == current_user.id
    )
    skill = db.execute(stmt).scalar_one_or_none()

    if not skill:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Skill not found"
        )

    if skill_data.proficiency_level is not None:
        skill.proficiency_level = skill_data.proficiency_level

    db.commit()
    db.refresh(skill)
    return skill


@router.delete("/{skill_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_skill(
    skill_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    """Delete a skill."""
    stmt = select(UserSkill).where(
        UserSkill.id == skill_id, UserSkill.user_id == current_user.id
    )
    skill = db.execute(stmt).scalar_one_or_none()

    if not skill:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Skill not found"
        )

    db.delete(skill)
    db.commit()
    return None


@router.post("/upload-resume", response_model=dict)
async def upload_resume(
    file: Annotated[UploadFile, File(...)],
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    """Extract skills from uploaded resume PDF."""
    if not file.filename.endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Only PDF files are allowed"
        )

    try:
        # Read file content
        content = await file.read()

        # Extract skills from PDF
        result = await skill_extractor.extract_from_pdf(content)

        # Update user's resume text
        current_user.resume_text = result["resume_text"]

        # Add skills to database
        added_count = 0
        extracted_skills = result["extracted_skills"]

        for skill_name in extracted_skills:
            # Check if skill already exists
            stmt = select(UserSkill).where(
                UserSkill.user_id == current_user.id, UserSkill.skill_name == skill_name
            )
            existing = db.execute(stmt).scalar_one_or_none()

            if not existing:
                new_skill = UserSkill(
                    user_id=current_user.id,
                    skill_name=skill_name,
                    proficiency_level=50,  # Default proficiency (0-100 scale)
                    source="resume",
                )
                db.add(new_skill)
                added_count += 1

        db.commit()

        return {
            "message": f"Successfully extracted {added_count} new skills from resume",
            "total_extracted": len(extracted_skills),
            "added": added_count,
        }

    except Exception as e:
        logger.error(f"Error processing resume: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error processing resume",
        ) from e
