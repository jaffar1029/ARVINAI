"""
Learning Path API endpoints.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.agents.agent_graph import run_agent_workflow
from app.database import get_db
from app.models.learning_path import LearningPath, Milestone
from app.models.skill import UserSkill
from app.models.user import User
from app.models.playlist import SkillPlaylist
from app.models.assessment import Assessment, AssessmentAttempt
from app.services.youtube_curator import youtube_curator
from app.services.background_tasks_service import populate_learning_path_resources
from app.schemas.roadmap import (
    LearningPathCreate,
    LearningPathResponse,
    RoadmapRequest,
)
from app.utils.auth_utils import get_current_user
from app.utils.logger import logger

router = APIRouter(prefix="/learning-paths", tags=["Learning Paths"])


@router.post("/generate", response_model=LearningPathResponse)
async def generate_learning_path(
    request: RoadmapRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    background_tasks: BackgroundTasks,
):
    """
    Generate a personalized learning path using AI agents.
    """
    try:
        # 0. Check if active path exists for this role
        stmt = select(LearningPath).where(
            LearningPath.user_id == current_user.id,
            LearningPath.target_role == request.target_role,
            LearningPath.status == "active"
        ).order_by(LearningPath.created_at.desc())
        
        existing_paths = db.execute(stmt).scalars().all()
        
        if existing_paths:
            if request.force_regenerate:
                logger.info(f"Archiving {len(existing_paths)} existing paths for regeneration")
                for path in existing_paths:
                    path.status = "archived"
                    db.add(path)
                db.commit()
            else:
                latest_path = existing_paths[0]
                logger.info(f"Returning existing active path {latest_path.id} for {request.target_role}")
                return latest_path

        # 0.5 Clear old assessment data for this user to ensure fresh start
        # This deletes ALL assessments for the user. If we want to be more specific (e.g. only for this role),
        # we'd need to link assessments to roles/paths, but currently they are just linked to user + skill.
        # Given the requirement "old quiz data for that user is not erased", a full wipe seems requested.
        logger.info(f"Clearing old assessment data for user {current_user.id}")
        db.query(AssessmentAttempt).filter(AssessmentAttempt.user_id == current_user.id).delete()
        db.query(Assessment).filter(Assessment.user_id == current_user.id).delete()
        # Note: We don't commit yet, we'll commit with the new path creation or we can commit now.
        # Committing now is safer to ensure it's done even if generation fails later, 
        # but transactional integrity might prefer all-or-nothing. 
        # Let's commit now to be sure.
        db.commit()

        # 1. Get user's current skills if not provided
        user_skills = request.current_skills
        if not user_skills:
            stmt = select(UserSkill).where(UserSkill.user_id == current_user.id)
            skills_result = db.execute(stmt).scalars().all()
            user_skills = [
                {
                    "skill_name": s.skill_name,
                    "proficiency_level": s.proficiency_level,
                }
                for s in skills_result
            ]

        # 2. Run the agent workflow
        final_state = await run_agent_workflow(
            user_id=current_user.id,
            target_role=request.target_role,
            user_skills=user_skills,
            missing_skills=request.missing_skills # Pass explicit missing skills
        )

        if final_state.get("error"):
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error generating learning path: {final_state['error']}",
            )

        # 3. Save to database
        learning_path_data = final_state.get("learning_path", {})
        
        # Create LearningPath record
        new_path = LearningPath(
            user_id=current_user.id,
            target_role=request.target_role,
            status="active",
            roadmap=learning_path_data,
        )
        db.add(new_path)
        db.flush()  # Get ID

        # Create Milestones from the weekly plan
        weekly_plan = learning_path_data.get("weekly_plan", [])
        milestones = []
        
        for week in weekly_plan:
            week_num = week.get("week", 0)
            week_skills = week.get("skills", [])
            week_milestones = week.get("milestones", [])
            week_resources = week.get("resources", [])
            
            for i, skill in enumerate(week_skills):
                # Skip heavy resource generation here - moved to background task
                
                milestone_resources = week_resources if i == 0 else []

                # Set first milestone to in_progress
                initial_status = "in_progress" if len(milestones) == 0 else "pending"

                milestone = Milestone(
                    learning_path_id=new_path.id,
                    skill_name=skill,
                    title=f"Week {week_num}: {skill}",
                    description=week_milestones[i] if i < len(week_milestones) else f"Learn {skill}",
                    order_index=week_num * 10 + i,
                    estimated_hours=week.get("estimated_hours", 10) // len(week_skills) if week_skills else 0,
                    status=initial_status,
                    resources=milestone_resources,
                    playlist_id=None # Will be populated by background task
                )
                db.add(milestone)
                milestones.append(milestone)

        db.commit()
        db.refresh(new_path)
        
        # Trigger background task for resource population
        background_tasks.add_task(populate_learning_path_resources, new_path.id, str(current_user.id))
        
        return new_path

    except Exception as e:
        logger.error(f"Error in generate_learning_path: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.get("/", response_model=list[LearningPathResponse])
async def get_my_learning_paths(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    """Get all learning paths for the current user."""
    stmt = (
        select(LearningPath)
        .where(LearningPath.user_id == current_user.id)
        .order_by(LearningPath.created_at.desc())
    )
    result = db.execute(stmt)
    return result.scalars().all()


@router.get("/{path_id}", response_model=LearningPathResponse)
async def get_learning_path(
    path_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    """Get a specific learning path."""
    stmt = select(LearningPath).where(
        LearningPath.id == path_id, LearningPath.user_id == current_user.id
    )
    path = db.execute(stmt).scalar_one_or_none()

    if not path:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Learning path not found"
        )

    return path
