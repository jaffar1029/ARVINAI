"""
API endpoints for Learning Modules.
"""

from typing import Annotated, List

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy import select, and_
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models.user import User
from app.models.learning_module import LearningModule, LearningModuleItem, UserLearningProgress
from app.models.learning_path import LearningPath
from app.utils.auth_utils import get_current_user
from app.services.learning_module_generator import module_generator
from app.services.background_tasks_service import generate_module_content
from pydantic import BaseModel
from app.utils.logger import logger

router = APIRouter(prefix="/learning/modules", tags=["Learning Modules"])

class ProgressUpdate(BaseModel):
    watched_seconds: int
    is_completed: bool = False



@router.get("/{roadmap_id}")
async def get_modules(
    roadmap_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    background_tasks: BackgroundTasks, 
):
    """Get all modules for a roadmap with user progress."""
    
    # 1. Check if modules exist
    logger.info(f"Fetching modules for Roadmap {roadmap_id}, User {current_user.id}")
    stmt = select(LearningModule).where(
        LearningModule.roadmap_id == roadmap_id,
        LearningModule.user_id == current_user.id
    ).options(
        joinedload(LearningModule.items).joinedload(LearningModuleItem.resource),
        joinedload(LearningModule.progress)
    ).order_by(LearningModule.step_number)
    
    modules = db.execute(stmt).unique().scalars().all()
    logger.info(f"Found {len(modules)} modules in DB")
    
    # 2. If no modules, generate them (Lazy Generation)
    if not modules:
        path = db.get(LearningPath, roadmap_id)
        if not path or path.user_id != current_user.id:
            raise HTTPException(404, "Roadmap not found")
            
        await module_generator.generate_modules_for_path(db, path)
        
        # Re-fetch
        modules = db.execute(stmt).unique().scalars().all()

    # 3. Format Response & Self-Healing
    result = []
    for mod in modules:
        # Self-healing: If module is unlocked but has no items, trigger generation
        if not mod.is_locked and not mod.items:
            # Only trigger if it's not Week 1 (Week 1 is usually handled at creation)
            # Or if it IS Week 1 and empty.
            logger.info(f"Self-healing: Triggering content generation for empty unlocked Module {mod.id} (Week {mod.step_number})")
            background_tasks.add_task(generate_module_content, mod.id, str(current_user.id))

        # Get module-level progress
        mod_progress = next((p for p in mod.progress if p.item_id is None), None)
        
        items_data = []
        for item in mod.items:
            # Get item-level progress
            item_prog = db.execute(
                select(UserLearningProgress).where(
                    UserLearningProgress.user_id == current_user.id,
                    UserLearningProgress.item_id == item.id
                )
            ).scalar_one_or_none()
            
            items_data.append({
                "id": item.id,
                "title": item.resource.title,
                "type": item.resource.resource_type,
                "url": item.resource.url,
                "thumbnail": item.resource.thumbnail_url,
                "duration": item.resource.duration_seconds,
                "provider": item.resource.provider,
                "progress": {
                    "watched_seconds": item_prog.watched_seconds if item_prog else 0,
                    "completed": item_prog.is_completed if item_prog else False
                }
            })
            
        result.append({
            "id": mod.id,
            "step": mod.step_number,
            "title": mod.title,
            "description": mod.description,
            "is_locked": mod.is_locked,
            "estimated_duration": mod.estimated_duration_minutes,
            "items": items_data,
            "is_completed": mod_progress.is_completed if mod_progress else False
        })
        
    return result

@router.post("/{module_id}/items/{item_id}/progress")
async def update_item_progress(
    module_id: int,
    item_id: int,
    progress: ProgressUpdate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    """Update progress for a specific video/resource."""
    
    # Find or create progress record
    stmt = select(UserLearningProgress).where(
        UserLearningProgress.user_id == current_user.id,
        UserLearningProgress.item_id == item_id
    )
    record = db.execute(stmt).scalar_one_or_none()
    
    if not record:
        record = UserLearningProgress(
            user_id=current_user.id,
            module_id=module_id,
            item_id=item_id
        )
        db.add(record)
        
    record.watched_seconds = progress.watched_seconds
    if progress.is_completed:
        record.is_completed = True
        
    db.commit()
    return {"status": "updated"}

@router.post("/{module_id}/unlock-next")
async def unlock_next_module(
    module_id: int,
    background_tasks: BackgroundTasks,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    """
    Called when a quiz is passed. Marks module as complete and unlocks next.
    """
    module = db.get(LearningModule, module_id)
    if not module or module.user_id != current_user.id:
        raise HTTPException(404, "Module not found")
        
    # Mark current as complete
    stmt = select(UserLearningProgress).where(
        UserLearningProgress.user_id == current_user.id,
        UserLearningProgress.module_id == module_id,
        UserLearningProgress.item_id == None
    )
    mod_progress = db.execute(stmt).scalar_one_or_none()
    
    if not mod_progress:
        mod_progress = UserLearningProgress(
            user_id=current_user.id,
            module_id=module_id,
            item_id=None # Module level
        )
        db.add(mod_progress)
        
    mod_progress.is_completed = True
    mod_progress.quiz_passed = True
    
    # Unlock next
    next_mod = db.execute(
        select(LearningModule).where(
            LearningModule.roadmap_id == module.roadmap_id,
            LearningModule.step_number == module.step_number + 1
        )
    ).scalar_one_or_none()
    
    if next_mod:
        next_mod.is_locked = False
        db.commit()
        
        logger.info(f"Module {module_id} completed. Unlocking next module: {next_mod.id} (Week {next_mod.step_number})")
        # Trigger content generation for the next module
        background_tasks.add_task(generate_module_content, next_mod.id, str(current_user.id))
        logger.info(f"Triggered background content generation for Module {next_mod.id}")
    else:
        logger.info(f"Module {module_id} completed. No next module found (Roadmap complete?)")
        db.commit()
        
    return {"status": "unlocked"}

@router.post("/{module_id}/generate")
async def trigger_module_generation(
    module_id: int,
    background_tasks: BackgroundTasks,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    """Manually trigger content generation for a module."""
    module = db.get(LearningModule, module_id)
    if not module or module.user_id != current_user.id:
        raise HTTPException(404, "Module not found")
        
    background_tasks.add_task(generate_module_content, module.id, str(current_user.id))
    return {"status": "generation_started", "message": f"Content generation started for module {module_id}"}
