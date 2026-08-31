"""Gamification endpoints - XP, achievements, streaks, leaderboards"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from app.core.database import get_db
from app.services.gamification_service import GamificationService
from app.api.dependencies import get_current_user
from app.models.user import User


router = APIRouter()


class XPAwardRequest(BaseModel):
    activity: str  # lesson_completed, perfect_score, daily_login, etc.
    metadata: Optional[dict] = None


@router.post("/xp/award")
async def award_xp(
    request: XPAwardRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Award XP to user for completing activities.
    
    Activities:
    - lesson_completed: 50 XP
    - perfect_score: 100 XP
    - daily_login: 10 XP
    - streak_milestone: 50 XP
    - challenge_won: 75 XP
    """
    try:
        service = GamificationService(db)
        
        result = await service.award_xp(
            user_id=str(current_user.id),
            activity=request.activity,
            metadata=request.metadata
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats")
async def get_user_stats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get comprehensive user gamification statistics.
    
    Returns:
    - Total XP and level
    - Current streak
    - Achievements unlocked
    - Leaderboard rank
    - Weekly activity
    """
    try:
        service = GamificationService(db)
        
        stats = await service.get_user_stats(str(current_user.id))
        
        return stats
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/achievements")
async def get_achievements(
    unlocked_only: bool = False,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get user achievements.
    
    Available achievements:
    - First Steps: Complete first lesson
    - Streak Master: 7-day streak
    - Polyglot: Learn 3 languages
    - Perfect Score: Get 100% on 10 lessons
    - Social Butterfly: Add 5 friends
    """
    try:
        service = GamificationService(db)
        
        achievements = await service.get_user_achievements(
            user_id=str(current_user.id),
            unlocked_only=unlocked_only
        )
        
        return {"achievements": achievements}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/streak")
async def get_streak(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get user's current learning streak.
    
    Returns:
    - Current streak days
    - Longest streak
    - Streak status (active/broken)
    - Next milestone
    """
    try:
        service = GamificationService(db)
        
        streak = await service.get_streak(str(current_user.id))
        
        return streak
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/leaderboard")
async def get_leaderboard(
    scope: str = Query("global", regex="^(global|friends|language)$"),
    language: Optional[str] = None,
    timeframe: str = Query("all_time", regex="^(daily|weekly|monthly|all_time)$"),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get leaderboard rankings.
    
    Scopes:
    - global: All users
    - friends: User's friends only
    - language: Users learning same language
    
    Timeframes:
    - daily: Today's XP
    - weekly: This week's XP
    - monthly: This month's XP
    - all_time: Total XP
    """
    try:
        service = GamificationService(db)
        
        leaderboard = await service.get_leaderboard(
            scope=scope,
            user_id=str(current_user.id),
            language=language,
            timeframe=timeframe,
            limit=limit
        )
        
        return leaderboard
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/level-info")
async def get_level_info(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get information about current level and next level.
    
    Returns:
    - Current level
    - Current XP
    - XP needed for next level
    - Progress percentage
    - Rewards at next level
    """
    try:
        service = GamificationService(db)
        
        stats = await service.get_user_stats(str(current_user.id))
        
        return {
            "current_level": stats.get("level", 1),
            "current_xp": stats.get("total_xp", 0),
            "xp_for_next_level": stats.get("xp_for_next_level", 100),
            "progress_percentage": stats.get("level_progress", 0)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/daily-login")
async def record_daily_login(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Record daily login and award XP.
    
    Awards:
    - 10 XP for daily login
    - Streak bonus if applicable
    - Achievement progress
    """
    try:
        service = GamificationService(db)
        
        result = await service.award_xp(
            user_id=str(current_user.id),
            activity="daily_login"
        )
        
        # Update streak
        streak = await service.calculate_streak(str(current_user.id))
        
        return {
            "xp_awarded": result.get("xp_awarded", 10),
            "new_total_xp": result.get("new_total_xp", 0),
            "level": result.get("level", 1),
            "streak_days": streak.get("current_streak", 0),
            "level_up": result.get("level_up", False)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
