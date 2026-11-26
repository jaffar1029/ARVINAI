from typing import Annotated, List, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.database import get_db
from app.models.user import User
from app.models.skill import UserSkill
from app.models.job_role import JobRole
from app.utils.auth_utils import get_current_user
from app.services.llm_service import llm_service
from app.utils.logger import logger

router = APIRouter(prefix="/gap-analysis", tags=["Gap Analysis"])

class GapAnalysisRequest(BaseModel):
    target_role: str

class SkillGap(BaseModel):
    skill_name: str
    current_level: str
    target_level: str
    gap_description: str
    priority: str # High, Medium, Low

class GapAnalysisResponse(BaseModel):
    target_role: str
    match_percentage: int
    missing_skills: List[str]
    gaps: List[SkillGap]
    strengths: List[str]
    summary: str

@router.post("/analyze", response_model=GapAnalysisResponse)
async def analyze_skill_gap(
    request: GapAnalysisRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    """
    Analyze the gap between user's current skills and a target job role.
    """
    # 1. Fetch User Skills
    stmt = select(UserSkill).where(UserSkill.user_id == current_user.id)
    user_skills = db.execute(stmt).scalars().all()
    
    skills_list = [
        f"{s.skill_name} ({s.proficiency_level}/100)" 
        for s in user_skills
    ]
    skills_str = ", ".join(skills_list) if skills_list else "No recorded skills"

    # 2. Construct LLM Prompt
    prompt = f"""
    Act as a Career Coach and Technical Recruiter.
    
    User Profile:
    - Current Skills: {skills_str}
    
    Target Role: {request.target_role}
    
    Perform a detailed Skill Gap Analysis.
    1. Identify critical skills missing for the target role.
    2. Identify skills that need improvement (gap between current and required level).
    3. Calculate an estimated "Match Percentage" (0-100).
    4. List current strengths relevant to the role.
    
    Respond with ONLY valid JSON in this format:
    {{
        "match_percentage": 45,
        "missing_skills": ["Skill A", "Skill B"],
        "gaps": [
            {{
                "skill_name": "Skill C", 
                "current_level": "Beginner", 
                "target_level": "Advanced", 
                "gap_description": "Need to master X and Y concepts",
                "priority": "High"
            }}
        ],
        "strengths": ["Skill D", "Skill E"],
        "summary": "Brief 2-sentence summary of the analysis."
    }}
    """

    # 3. Call LLM
    try:
        analysis = await llm_service.generate_json(prompt)
        
        return GapAnalysisResponse(
            target_role=request.target_role,
            match_percentage=analysis.get("match_percentage", 0),
            missing_skills=analysis.get("missing_skills", []),
            gaps=[
                SkillGap(**gap) for gap in analysis.get("gaps", [])
            ],
            strengths=analysis.get("strengths", []),
            summary=analysis.get("summary", "Analysis complete.")
        )
        
    except Exception as e:
        logger.error(f"Gap analysis failed: {e}")
        raise HTTPException(500, "Failed to generate gap analysis")

@router.get("/roles")
async def get_suggested_roles(
    db: Annotated[Session, Depends(get_db)],
):
    """Get a list of common job roles for autocomplete."""
    # In a real app, we'd fetch from JobRole table
    # For now, return a static list or fetch if seeded
    stmt = select(JobRole.role_name).limit(20)
    roles = db.execute(stmt).scalars().all()
    
    if not roles:
        return [
            "Full Stack Developer", "Data Scientist", "DevOps Engineer", 
            "Product Manager", "UI/UX Designer", "Machine Learning Engineer",
            "Cloud Architect", "Cybersecurity Analyst"
        ]
    return roles
