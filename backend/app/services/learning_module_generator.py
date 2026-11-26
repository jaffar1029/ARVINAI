"""
Service to generate structured learning modules.
"""

from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.learning_module import LearningModule, LearningModuleItem, SkillResource
from app.models.learning_path import LearningPath
from app.services.youtube_service import youtube_service
from app.services.quiz_generator import quiz_generator
from app.models.assessment import Assessment
from app.utils.logger import logger

class LearningModuleGenerator:
    
    async def generate_modules_for_path(self, db: Session, learning_path: LearningPath):
        """
        Converts a high-level LearningPath roadmap into concrete LearningModules.
        """
        roadmap = learning_path.roadmap
        if not roadmap or "weekly_plan" not in roadmap:
            logger.warning("Invalid roadmap format")
            return

        weekly_plan = roadmap.get("weekly_plan", [])
        
        for week in weekly_plan:
            week_num = week.get("week")
            skills = week.get("skills", [])
            
            # Create Module
            module = LearningModule(
                user_id=learning_path.user_id,
                roadmap_id=learning_path.id,
                step_number=week_num,
                title=f"Week {week_num}: {', '.join(skills)}",
                description=f"Focus: {week.get('focus', 'Skill acquisition')}",
                is_locked=(week_num > 1), # Lock all except first
                estimated_duration_minutes=0
            )
            db.add(module)
            db.flush() # Get ID
            
            total_duration = 0
            item_order = 1
            
            # For each skill in the week, fetch resources
            for skill in skills:
                # 1. Get Videos
                videos = await youtube_service.search_and_rank_videos(skill, limit=5)
                
                for vid in videos:
                    # Create/Get Resource
                    resource = await self._get_or_create_resource(db, vid, skill, "video", "youtube")
                    
                    # Link to Module
                    item = LearningModuleItem(
                        module_id=module.id,
                        resource_id=resource.id,
                        order_index=item_order,
                        is_required=True
                    )
                    db.add(item)
                    
                    total_duration += (resource.duration_seconds or 0) // 60
                    item_order += 1

            # Update duration
            module.estimated_duration_minutes = total_duration
            
            # Generate Assessment for this module
            await self._generate_module_assessment(db, module, skills)
            
        db.commit()

    async def _get_or_create_resource(self, db: Session, data: dict, skill: str, r_type: str, provider: str) -> SkillResource:
        """Helper to deduplicate resources."""
        provider_id = data['id'] if isinstance(data['id'], str) else data['id']['videoId']
        
        stmt = select(SkillResource).where(
            SkillResource.provider == provider,
            SkillResource.provider_id == provider_id
        )
        existing = db.execute(stmt).scalar_one_or_none()
        
        if existing:
            return existing
            
        # Create new
        snippet = data.get('snippet', {})
        resource = SkillResource(
            skill_name=skill,
            resource_type=r_type,
            provider=provider,
            provider_id=provider_id,
            title=snippet.get('title', 'Unknown Resource'),
            url=f"https://www.youtube.com/watch?v={provider_id}" if provider == 'youtube' else data.get('url'),
            duration_seconds=data.get('duration_seconds'),
            thumbnail_url=snippet.get('thumbnails', {}).get('high', {}).get('url'),
            description=snippet.get('description'),
            score=data.get('custom_score', 0.0),
            metadata_json=data
        )
        db.add(resource)
        db.flush()
        return resource

    async def _generate_module_assessment(self, db: Session, module: LearningModule, skills: list[str]):
        """Generate and link a quiz for the module."""
        # We'll create an Assessment linked to the user (via the new user_id field)
        # For now, we just generate it. The frontend will fetch it by skill name or we can link it explicitly.
        # Since a module might have multiple skills, we pick the primary one or mix them.
        primary_skill = skills[0] if skills else "General"
        
        # Check if exists
        stmt = select(Assessment).where(
            Assessment.user_id == module.user_id,
            Assessment.skill_name == f"{primary_skill} (Week {module.step_number})"
        )
        existing = db.execute(stmt).scalar_one_or_none()
        
        if not existing:
            quiz_data = await quiz_generator.generate_quiz(primary_skill, "intermediate", 10)
            
            assessment = Assessment(
                user_id=module.user_id,
                skill_name=f"{primary_skill} (Week {module.step_number})", # Unique name for this module
                difficulty_level="intermediate",
                questions=quiz_data.get("questions", []),
                total_points=100,
                passing_score=70
            )
            db.add(assessment)

module_generator = LearningModuleGenerator()
