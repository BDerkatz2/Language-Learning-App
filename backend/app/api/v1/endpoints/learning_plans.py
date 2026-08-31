"""Learning plan endpoints"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from app.core.database import get_db
from app.services.learning_plan_service import LearningPlanService
from app.api.dependencies import get_current_user
from app.models.user import User


router = APIRouter()


class LearningPlanRequest(BaseModel):
    language: str
    target_level: str  # A1, A2, B1, B2, C1, C2
    time_commitment: int  # hours per week
    focus_areas: Optional[list[str]] = None  # speaking, listening, reading, writing
    current_level: Optional[str] = None


class ProgressUpdate(BaseModel):
    lesson_id: str
    completed: bool
    score: Optional[float] = None
    time_spent: Optional[int] = None  # minutes


@router.post("/generate")
async def generate_learning_plan(
    request: LearningPlanRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Generate AI-powered personalized learning plan.
    
    Creates a customized curriculum based on:
    - Target proficiency level (CEFR)
    - Available time commitment
    - Focus areas (speaking, listening, etc.)
    - Current skill level
    """
    try:
        service = LearningPlanService(db)
        
        plan = await service.create_learning_plan(
            user_id=str(current_user.id),
            language=request.language,
            target_level=request.target_level,
            time_commitment=request.time_commitment,
            focus_areas=request.focus_areas,
            current_level=request.current_level
        )
        
        return plan
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/")
async def get_learning_plans(
    language: Optional[str] = None,
    active_only: bool = True,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get user's learning plans"""
    try:
        service = LearningPlanService(db)
        
        plans = await service.get_user_learning_plans(
            user_id=str(current_user.id),
            language=language,
            active_only=active_only
        )
        
        return {"plans": plans}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{plan_id}")
async def get_learning_plan(
    plan_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get specific learning plan details"""
    try:
        service = LearningPlanService(db)
        
        plan = await service.get_learning_plan(plan_id)
        
        if not plan:
            raise HTTPException(status_code=404, detail="Learning plan not found")
        
        # Verify ownership
        if plan["user_id"] != str(current_user.id):
            raise HTTPException(status_code=403, detail="Access denied")
        
        return plan
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{plan_id}/progress")
async def update_progress(
    plan_id: str,
    update: ProgressUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update learning progress for a lesson.
    
    Automatically adjusts plan difficulty based on performance.
    """
    try:
        service = LearningPlanService(db)
        
        result = await service.update_progress(
            user_id=str(current_user.id),
            plan_id=plan_id,
            lesson_id=update.lesson_id,
            completed=update.completed,
            score=update.score,
            time_spent=update.time_spent
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{plan_id}/next-lesson")
async def get_next_lesson(
    plan_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get next recommended lesson based on progress and performance.
    
    Uses adaptive learning algorithm to select optimal next lesson.
    """
    try:
        service = LearningPlanService(db)
        
        lesson = await service.get_next_lesson(
            user_id=str(current_user.id),
            plan_id=plan_id
        )
        
        if not lesson:
            return {"message": "No more lessons available", "completed": True}
        
        return lesson
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{plan_id}/adjust-difficulty")
async def adjust_difficulty(
    plan_id: str,
    direction: str = Query(..., regex="^(easier|harder)$"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Manually adjust plan difficulty.
    
    Direction: 'easier' or 'harder'
    """
    try:
        service = LearningPlanService(db)
        
        result = await service.adjust_plan_difficulty(
            plan_id=plan_id,
            direction=direction
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/progress/overview")
async def get_progress_overview(
    language: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get overall learning progress across all plans.
    
    Returns:
    - Completion percentage
    - Time invested
    - Skill improvements
    - Upcoming milestones
    """
    try:
        service = LearningPlanService(db)
        
        overview = await service.get_progress_overview(
            user_id=str(current_user.id),
            language=language
        )
        
        return overview
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
