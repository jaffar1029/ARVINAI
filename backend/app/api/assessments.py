"""
Assessment API endpoints.
"""

import re
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from pydantic import BaseModel
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.assessment import Assessment, AssessmentAttempt
from app.models.learning_path import LearningPath, Milestone
from app.models.learning_module import LearningModule, UserLearningProgress
from app.models.user import User
from app.services.quiz_generator import quiz_generator
from app.services.background_tasks_service import generate_module_content
from app.utils.auth_utils import get_current_user
from app.utils.logger import logger

router = APIRouter(prefix="/assessments", tags=["Assessments"])


class AssessmentGenerateRequest(BaseModel):
    skill_name: str
    difficulty: str = "beginner"


@router.post("/generate")
async def generate_assessment_endpoint(
    request: AssessmentGenerateRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    """
    Generate an assessment for a specific skill (POST version).
    """
    return await get_assessment(
        skill_name=request.skill_name,
        current_user=current_user,
        db=db,
        difficulty=request.difficulty
    )


@router.get("/{skill_name}")
async def get_assessment(
    skill_name: str,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    difficulty: str = "beginner",
):
    """
    Get or generate an assessment for a specific skill.
    """
    try:
        # Check if assessment exists
        stmt = select(Assessment).where(
            Assessment.skill_name == skill_name,
            Assessment.difficulty_level == difficulty,
            Assessment.user_id == current_user.id
        )
        assessment = db.execute(stmt).scalar_one_or_none()

        # If assessment doesn't exist OR has fewer than 10 questions, generate/regenerate it
        if not assessment or len(assessment.questions) < 10:
            logger.info(f"Generating new assessment for {skill_name} (Existing: {assessment is not None})")
            
            # Generate new assessment
            quiz_data = await quiz_generator.generate_quiz(
                skill_name=skill_name,
                difficulty_level=difficulty,
                question_count=10
            )
            
            if assessment:
                # Update existing assessment
                assessment.questions = quiz_data.get("questions", [])
                assessment.total_points = quiz_data.get("total_points", 100)
                assessment.passing_score = quiz_data.get("passing_score", 60)
                assessment.time_limit_minutes = quiz_data.get("time_limit_minutes", 15)
            else:
                # Create new assessment
                assessment = Assessment(
                    skill_name=skill_name,
                    difficulty_level=difficulty,
                    user_id=current_user.id,
                    questions=quiz_data.get("questions", []),
                    total_points=quiz_data.get("total_points", 100),
                    passing_score=quiz_data.get("passing_score", 60),
                    time_limit_minutes=quiz_data.get("time_limit_minutes", 15)
                )
                db.add(assessment)
            
            db.commit()
            db.refresh(assessment)

        # Return assessment (hide correct answers if needed, but for now sending full)
        # Ideally we should strip is_correct from options for the client
        response_questions = []
        for q in assessment.questions:
            q_copy = q.copy()
            for opt in q_copy.get("options", []):
                opt.pop("is_correct", None)
            q_copy.pop("explanation", None)
            response_questions.append(q_copy)

        return {
            "id": assessment.id,
            "skill_name": assessment.skill_name,
            "difficulty_level": assessment.difficulty_level,
            "questions": response_questions,
            "time_limit_minutes": assessment.time_limit_minutes
        }

    except Exception as e:
        logger.error(f"Error getting assessment: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/")
async def list_assessments(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    """List all available assessments."""
    try:
        stmt = select(Assessment).where(Assessment.user_id == current_user.id)
        assessments = db.execute(stmt).scalars().all()
        
        # Filter out answers from questions if we want to be safe, 
        # but for the list view we might not even need questions.
        # Let's return a simplified list.
        results = []
        for a in assessments:
            results.append({
                "id": a.id,
                "title": f"Assessment: {a.skill_name}",
                "skill_name": a.skill_name,
                "difficulty": a.difficulty_level,
                "questions": a.questions if a.questions else [] # Ensure list
            })
        return results
    except Exception as e:
        logger.error(f"Error listing assessments: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.post("/{assessment_id}/submit")
async def submit_assessment(
    assessment_id: int,
    answers: list[dict], # [{question_id: "q1", selected_option_id: "A"}]
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    background_tasks: BackgroundTasks,
):
    """
    Submit assessment answers and get results.
    """
    try:
        # Get assessment
        assessment = db.get(Assessment, assessment_id)
        if not assessment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Assessment not found"
            )

        # Grade quiz
        result = quiz_generator.grade_quiz(assessment.questions, answers)

        # Save attempt
        attempt = AssessmentAttempt(
            assessment_id=assessment.id,
            user_id=current_user.id,
            answers=answers,
            score=result["score"],
            passed=result["passed"],
            time_taken_seconds=0 # TODO: Track time
        )
        db.add(attempt)
        
        # Update Milestone status if passed
        if result["passed"]:
            # Find pending milestone for this skill
            # Try exact match first
            stmt = select(Milestone).where(
                Milestone.skill_name == assessment.skill_name,
                Milestone.status != "completed"
            ).join(Milestone.learning_path).where(
                LearningPath.user_id == current_user.id,
                LearningPath.status == "active"
            )
            milestone = db.execute(stmt).scalar_one_or_none()
            
            # If not found, try to parse "Skill (Week X)" format
            if not milestone:
                # Try to extract skill name and week number
                # Format: "Skill Name (Week X)"
                match = re.search(r"(.+) \(Week (\d+)\)", assessment.skill_name)
                if match:
                    skill_part = match.group(1).strip()
                    week_num = int(match.group(2))
                    
                    # Try to find milestone by skill name AND week
                    stmt = select(Milestone).where(
                        Milestone.title.like(f"Week {week_num}:%"),
                        Milestone.skill_name == skill_part,
                        Milestone.status != "completed"
                    ).join(Milestone.learning_path).where(
                        LearningPath.user_id == current_user.id,
                        LearningPath.status == "active"
                    )
                    milestone = db.execute(stmt).scalar_one_or_none()
                    
                    # Fallback: If skill name doesn't match exactly, try just week number (risky if multiple)
                    if not milestone:
                        stmt = select(Milestone).where(
                            Milestone.title.like(f"Week {week_num}:%"),
                            Milestone.status != "completed"
                        ).join(Milestone.learning_path).where(
                            LearningPath.user_id == current_user.id,
                            LearningPath.status == "active"
                        )
                        # Use first() instead of scalar_one_or_none() to avoid crash on multiple results
                        milestone = db.execute(stmt).scalars().first()

            if milestone:
                milestone.status = "completed"
                milestone.completed = True
                milestone.completed_at = attempt.completed_at
                
                # Update Learning Path Progress
                learning_path = db.get(LearningPath, milestone.learning_path_id)
                
                # Flush changes so the count query sees the updated status
                db.flush()
                
                if learning_path:
                     # Count total and completed milestones again after flush
                    total_milestones = db.execute(
                        select(func.count(Milestone.id)).where(
                            Milestone.learning_path_id == learning_path.id
                        )
                    ).scalar() or 0
                    
                    completed_milestones = db.execute(
                        select(func.count(Milestone.id)).where(
                            Milestone.learning_path_id == learning_path.id,
                            Milestone.status == "completed"
                        )
                    ).scalar() or 0
                    
                    if total_milestones > 0:
                        progress = (completed_milestones / total_milestones) * 100
                        learning_path.overall_progress = round(progress, 2)
                        
                        if progress >= 100:
                            learning_path.status = "completed"

                # Sync Learning Module Progress
                current_week_match = re.search(r"Week (\d+):", milestone.title)
                if current_week_match:
                    current_week_num = int(current_week_match.group(1))
                    current_mod = db.execute(select(LearningModule).where(
                        LearningModule.roadmap_id == milestone.learning_path_id,
                        LearningModule.step_number == current_week_num
                    )).scalar_one_or_none()
                    
                    if current_mod:
                        # Update UserLearningProgress
                        stmt = select(UserLearningProgress).where(
                            UserLearningProgress.user_id == current_user.id,
                            UserLearningProgress.module_id == current_mod.id,
                            UserLearningProgress.item_id == None
                        )
                        mod_progress = db.execute(stmt).scalar_one_or_none()
                        
                        if not mod_progress:
                            mod_progress = UserLearningProgress(
                                user_id=current_user.id,
                                module_id=current_mod.id,
                                item_id=None
                            )
                            db.add(mod_progress)
                        
                        mod_progress.is_completed = True
                        mod_progress.quiz_passed = True
                
                # Unlock next milestone
                # Find the next milestone by order_index
                next_milestone = db.execute(
                    select(Milestone)
                    .where(
                        Milestone.learning_path_id == milestone.learning_path_id,
                        Milestone.order_index > milestone.order_index
                    )
                    .order_by(Milestone.order_index.asc())
                    .limit(1)
                ).scalar_one_or_none()

                if next_milestone:
                    logger.info(f"Unlocking next milestone: {next_milestone.title} (ID: {next_milestone.id})")
                    next_milestone.status = "in_progress"
                    
                    # Trigger content generation for the next week
                    # Parse week number from next milestone title "Week X: ..."
                    next_week_match = re.search(r"Week (\d+):", next_milestone.title)
                    if next_week_match:
                        next_week_num = int(next_week_match.group(1))
                        
                        # Find the LearningModule for this week
                        next_module = db.execute(select(LearningModule).where(
                            LearningModule.roadmap_id == milestone.learning_path_id,
                            LearningModule.step_number == next_week_num
                        )).scalar_one_or_none()
                        
                        if next_module:
                            if next_module.is_locked:
                                logger.info(f"Unlocking Module {next_module.id} (Week {next_week_num})")
                                next_module.is_locked = False
                                db.add(next_module)
                                
                                # Trigger content generation
                                logger.info(f"Triggering content generation for Week {next_week_num} (Module {next_module.id})")
                                background_tasks.add_task(generate_module_content, next_module.id, str(current_user.id))
                            else:
                                logger.info(f"Module {next_module.id} (Week {next_week_num}) is already unlocked")
                        else:
                            logger.warning(f"Next module for Week {next_week_num} not found!")
                
        db.commit()

        return result

    except Exception as e:
        logger.error(f"Error submitting assessment: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
