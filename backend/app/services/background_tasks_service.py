import asyncio
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.learning_path import LearningPath, Milestone
from app.models.playlist import SkillPlaylist
from app.models.learning_module import LearningModule, LearningModuleItem, SkillResource
from app.models.assessment import Assessment
from app.services.youtube_curator import youtube_curator
from app.services.youtube_service import youtube_service
from app.services.quiz_generator import quiz_generator
from app.api.websockets import manager
from app.utils.logger import logger
from sqlalchemy import select

from app.services.llm_service import llm_service
from app.services.reading_resource_service import reading_resource_service
import hashlib

async def generate_module_content(module_id: int, user_id: str):
    """
    Generates content (videos, readings, quiz) for a specific module.
    """
    logger.info(f"Starting content generation for module {module_id} (User: {user_id})")
    
    # Phase 1: Gather initial context (Short DB interaction)
    db = SessionLocal()
    try:
        module = db.get(LearningModule, module_id)
        if not module:
            logger.error(f"Module {module_id} not found")
            return

        roadmap_id = module.roadmap_id
        week_num = module.step_number
        logger.info(f"Processing Week {week_num} for Roadmap {roadmap_id}")
        
        # Fetch roadmap to get skills
        learning_path = db.get(LearningPath, roadmap_id)
        if not learning_path:
            logger.error(f"Learning path {roadmap_id} not found")
            return

        weekly_plan = learning_path.roadmap.get("weekly_plan", [])
        week_data = next((w for w in weekly_plan if w.get("week") == week_num), None)
        
        if not week_data:
            logger.error(f"Week {week_num} data not found in roadmap")
            return

        skills = week_data.get("skills", [])
        logger.info(f"Skills to process for Week {week_num}: {skills}")
        
        if not skills:
            logger.warning(f"No skills found for Week {week_num}. Trying fallback to focus/title.")
            fallback_skill = week_data.get("focus") or week_data.get("title") or f"Week {week_num} Topic"
            if ":" in fallback_skill:
                fallback_skill = fallback_skill.split(":", 1)[1].strip()
            skills = [fallback_skill]
            logger.info(f"Using fallback skill: {skills}")
            
    except Exception as e:
        logger.error(f"Error fetching module context: {e}")
        return
    finally:
        db.close()

    # Notify start
    await manager.broadcast_event(str(user_id), "progress_update", {
        "roadmap_id": roadmap_id,
        "week": week_num,
        "message": f"Curating content for Week {week_num}..."
    })

    total_duration = 0
    item_order = 1

    for i, skill in enumerate(skills):
        logger.info(f"Processing skill {i+1}/{len(skills)}: {skill}")
        
        difficulty = "beginner"
        if week_num > 6:
            difficulty = "advanced"
        elif week_num > 2:
            difficulty = "intermediate"

        # 1. Fetch YouTube Playlist (Async, No DB Lock)
        playlist_data = {"videos": []}
        try:
            await manager.broadcast_event(str(user_id), "progress_update", {
                "roadmap_id": roadmap_id,
                "message": f"Finding {difficulty} videos for {skill}..."
            })
            
            logger.info(f"Curating YouTube videos for skill: {skill} ({difficulty})")
            playlist_data = await youtube_curator.curate_skill_playlist(
                skill_name=skill,
                difficulty_level=difficulty,
                video_count=5
            )
            logger.info(f"Found {len(playlist_data.get('videos', []))} videos for {skill}")
        except Exception as e:
            logger.error(f"YouTube curation failed for {skill}: {e}")

        # 2. Save Playlist & Videos (Short DB interaction)
        if playlist_data.get("videos"):
            db = SessionLocal()
            try:
                # Check for existing playlist
                skill_playlist_name = f"{skill} (Roadmap {roadmap_id})"
                existing_playlist = db.execute(select(SkillPlaylist).where(
                    SkillPlaylist.skill_name == skill_playlist_name
                )).scalar_one_or_none()

                if existing_playlist:
                    playlist = existing_playlist
                    # Optionally update videos if needed, but for now just use existing
                    logger.info(f"Using existing SkillPlaylist {playlist.id}")
                else:
                    playlist = SkillPlaylist(
                        skill_name=skill_playlist_name,
                        videos=playlist_data.get("videos", []),
                        total_duration_minutes=playlist_data.get("total_duration_minutes", 0),
                        difficulty_level="beginner",
                        video_count=playlist_data.get("video_count", 0),
                        description=f"Curated for {skill}"
                    )
                    db.add(playlist)
                    db.flush()
                    logger.info(f"Created SkillPlaylist {playlist.id}")
                
                # Update Milestone
                milestone_stmt = select(Milestone).where(
                    Milestone.learning_path_id == roadmap_id,
                    Milestone.skill_name.ilike(skill),
                    Milestone.title.like(f"Week {week_num}%")
                )
                milestone = db.execute(milestone_stmt).scalar_one_or_none()
                if milestone:
                    milestone.playlist_id = playlist.id
                    db.add(milestone)
                    
                    await manager.broadcast_event(str(user_id), "playlist_video_added", {
                        "roadmap_id": roadmap_id,
                        "milestone_id": milestone.id,
                        "skill": skill,
                        "playlist_id": playlist.id,
                        "videos": playlist.videos
                    })

                # Add videos to module
                videos = playlist_data.get("videos", [])
                for vid in videos:
                    try:
                        resource = await _get_or_create_resource(db, vid, skill, "video", "youtube")
                        
                        existing_item = db.execute(select(LearningModuleItem).where(
                            LearningModuleItem.module_id == module_id,
                            LearningModuleItem.resource_id == resource.id
                        )).scalar_one_or_none()

                        if not existing_item:
                            item = LearningModuleItem(
                                module_id=module_id,
                                resource_id=resource.id,
                                order_index=item_order,
                                is_required=True
                            )
                            db.add(item)
                            total_duration += (resource.duration_seconds or 0) // 60
                            item_order += 1
                            
                            await manager.broadcast_event(str(user_id), "module_item_added", {
                                "roadmap_id": roadmap_id,
                                "module_id": module_id,
                                "resource": {
                                    "id": resource.id,
                                    "title": resource.title,
                                    "type": "video",
                                    "url": resource.url,
                                    "thumbnail": resource.thumbnail_url,
                                    "duration": resource.duration_seconds
                                }
                            })
                    except Exception as e:
                        logger.error(f"Error adding video resource: {e}")

                db.commit()
            except Exception as e:
                logger.error(f"Error saving playlist/videos to DB: {e}")
                db.rollback()
            finally:
                db.close()

        # 3. Generate & Save Articles (Async then Short DB)
        try:
            await manager.broadcast_event(str(user_id), "progress_update", {
                "roadmap_id": roadmap_id,
                "message": f"Finding articles for {skill}..."
            })
            
            articles_data = await reading_resource_service.generate_reading_resources(skill, count=3)
            
            if isinstance(articles_data, list) and articles_data:
                db = SessionLocal()
                try:
                    for article in articles_data:
                        try:
                            resource = await _get_or_create_resource(db, article, skill, article.get('type', 'article'), article.get('provider', 'web'))
                            
                            existing_item = db.execute(select(LearningModuleItem).where(
                                LearningModuleItem.module_id == module_id,
                                LearningModuleItem.resource_id == resource.id
                            )).scalar_one_or_none()

                            if not existing_item:
                                item = LearningModuleItem(
                                    module_id=module_id,
                                    resource_id=resource.id,
                                    order_index=item_order,
                                    is_required=False
                                )
                                db.add(item)
                                item_order += 1
                                
                                await manager.broadcast_event(str(user_id), "module_item_added", {
                                    "roadmap_id": roadmap_id,
                                    "module_id": module_id,
                                    "resource": {
                                        "id": resource.id,
                                        "title": resource.title,
                                        "type": resource.resource_type,
                                        "url": resource.url,
                                        "provider": resource.provider,
                                        "duration": article.get('estimated_read_time_minutes', 10) * 60
                                    }
                                })
                        except Exception as e:
                            logger.error(f"Error adding article resource: {e}")
                    db.commit()
                except Exception as e:
                    logger.error(f"Error saving articles to DB: {e}")
                    db.rollback()
                finally:
                    db.close()
                    
        except Exception as e:
            logger.error(f"Error generating articles for {skill}: {e}")

    # 4. Update Module Duration (Short DB)
    db = SessionLocal()
    try:
        module = db.get(LearningModule, module_id)
        if module:
            module.estimated_duration_minutes = total_duration
            db.add(module)
            db.commit()
    except Exception as e:
        logger.error(f"Error updating module duration: {e}")
    finally:
        db.close()
    
    # 5. Generate & Save Assessment (Async then Short DB)
    try:
        await manager.broadcast_event(str(user_id), "progress_update", {
            "roadmap_id": roadmap_id,
            "message": f"Generating quiz for Week {week_num}..."
        })
        
        primary_skill = skills[0] if skills else "General"
        quiz_data = await quiz_generator.generate_quiz(primary_skill, "intermediate", 10)
        
        db = SessionLocal()
        try:
            assessment = Assessment(
                user_id=int(user_id),
                skill_name=f"{primary_skill} (Week {week_num})",
                difficulty_level="intermediate",
                questions=quiz_data.get("questions", []),
                total_points=100,
                passing_score=70
            )
            db.add(assessment)
            db.commit()
            db.refresh(assessment)
            
            await manager.broadcast_event(str(user_id), "assessment_ready", {
                "roadmap_id": roadmap_id,
                "module_id": module_id,
                "assessment_id": assessment.id,
                "skill": primary_skill
            })
        except Exception as e:
            logger.error(f"Error saving assessment: {e}")
            db.rollback()
        finally:
            db.close()
            
    except Exception as e:
        logger.error(f"Error generating assessment for week {week_num}: {e}")

    # Notify completion
    logger.info(f"Content generation completed for Week {week_num}")
    await manager.broadcast_event(str(user_id), "progress_update", {
        "roadmap_id": roadmap_id,
        "week": week_num,
        "status": "completed",
        "message": f"Week {week_num} content ready!"
    })

async def populate_learning_path_resources(roadmap_id: int, user_id: str):
    """
    Background task to create module shells and populate the first week.
    """
    logger.info(f"Starting background resource population for roadmap {roadmap_id}")
    
    db = SessionLocal()
    try:
        # Fetch the roadmap
        stmt = select(LearningPath).where(LearningPath.id == roadmap_id)
        learning_path = db.execute(stmt).scalar_one_or_none()
        
        if not learning_path:
            logger.error(f"Roadmap {roadmap_id} not found in background task")
            return

        roadmap_data = learning_path.roadmap
        weekly_plan = roadmap_data.get("weekly_plan", [])
        
        # Notify start
        await manager.broadcast_event(str(user_id), "progress_update", {
            "roadmap_id": roadmap_id,
            "status": "started",
            "message": "Initializing learning path..."
        })

        first_module_id = None

        # 1. Create ALL Module Shells first
        for week in weekly_plan:
            week_num = week.get("week", 0)
            skills = week.get("skills", [])
            
            # Check if module exists
            existing = db.execute(select(LearningModule).where(
                LearningModule.roadmap_id == roadmap_id,
                LearningModule.step_number == week_num
            )).scalar_one_or_none()

            if not existing:
                module = LearningModule(
                    user_id=int(user_id),
                    roadmap_id=roadmap_id,
                    step_number=week_num,
                    title=f"Week {week_num}: {', '.join(skills)}",
                    description=f"Focus: {week.get('focus', 'Skill acquisition')}",
                    is_locked=(week_num > 1),
                    estimated_duration_minutes=0
                )
                db.add(module)
                db.flush()
                
                if week_num == 1:
                    first_module_id = module.id
                
                # Notify module created (so UI shows the list)
                await manager.broadcast_event(str(user_id), "module_generated", {
                    "roadmap_id": roadmap_id,
                    "module_id": module.id,
                    "week": week_num,
                    "title": module.title,
                    "description": module.description
                })

        db.commit()

        # 2. Trigger content generation ONLY for Week 1
        if first_module_id:
            await generate_module_content(first_module_id, user_id)

        # Notify completion of initialization
        await manager.broadcast_event(str(user_id), "progress_update", {
            "roadmap_id": roadmap_id,
            "status": "ready",
            "message": "Roadmap initialized. Week 1 content generating..."
        })

    except Exception as e:
        logger.error(f"Fatal error in background task: {e}")
        await manager.broadcast_event(str(user_id), "error", {
            "roadmap_id": roadmap_id,
            "message": f"Generation failed: {str(e)}"
        })
    finally:
        db.close()

async def _get_or_create_resource(db: Session, data: dict, skill: str, r_type: str, provider: str) -> SkillResource:
    """Helper to deduplicate resources."""
    # Handle different video object structures
    if 'id' in data and isinstance(data['id'], dict) and 'videoId' in data['id']:
        provider_id = data['id']['videoId']
    elif 'id' in data and isinstance(data['id'], str):
        provider_id = data['id']
    elif 'video_id' in data:
        provider_id = data['video_id']
    elif 'url' in data:
        # Use hash of URL as ID for articles/web resources to avoid length limits
        url = data['url']
        provider_id = hashlib.md5(url.encode()).hexdigest()
    else:
        provider_id = "unknown"

    stmt = select(SkillResource).where(
        SkillResource.provider == provider,
        SkillResource.provider_id == provider_id
    )
    existing = db.execute(stmt).scalar_one_or_none()
    
    if existing:
        return existing
        
    # Create new
    snippet = data.get('snippet', {})
    title = snippet.get('title') or data.get('title') or 'Unknown Resource'
    desc = snippet.get('description') or data.get('description')
    thumb = snippet.get('thumbnails', {}).get('high', {}).get('url') or data.get('thumbnail_url')
    
    # Calculate duration
    duration = data.get('duration_seconds', 0)
    if duration == 0 and 'estimated_read_time_minutes' in data:
        duration = data['estimated_read_time_minutes'] * 60
    
    resource = SkillResource(
        skill_name=skill,
        resource_type=r_type,
        provider=provider,
        provider_id=provider_id,
        title=title,
        url=f"https://www.youtube.com/watch?v={provider_id}" if provider == 'youtube' else data.get('url'),
        duration_seconds=duration,
        thumbnail_url=thumb,
        description=desc,
        score=data.get('custom_score', 0.0),
        metadata_json=data
    )
    db.add(resource)
    db.flush()
    return resource
