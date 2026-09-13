"""API endpoints for analytics and progress tracking"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from app.core.database import get_db, get_redis
from app.core.cache import CacheService
from app.services.analytics_service import AnalyticsService
from app.api.dependencies import get_current_user
from app.models.user import User


router = APIRouter()


async def get_analytics_service(db: AsyncSession = Depends(get_db)) -> AnalyticsService:
    """Dependency to get analytics service"""
    redis_client = get_redis()
    cache_service = CacheService(redis_client) if redis_client else None
    return AnalyticsService(db=db, cache_service=cache_service)


@router.get("/overview")
async def get_analytics_overview(
    current_user: User = Depends(get_current_user),
    service: AnalyticsService = Depends(get_analytics_service)
):
    """
    Get comprehensive analytics overview for the current user.

    Returns:
    - Summary statistics (lessons, time, score, streak, XP, level)
    - Recent activity (today, week, month)
    - Achievements count
    """
    try:
        overview = await service.get_user_overview(str(current_user.id))
        return overview
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/by-language")
async def get_progress_by_language(
    current_user: User = Depends(get_current_user),
    service: AnalyticsService = Depends(get_analytics_service)
):
    """
    Get progress breakdown by language.

    Returns lessons completed, average score, and study time for each language.
    """
    try:
        progress = await service.get_progress_by_language(str(current_user.id))
        return progress
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/activity-history")
async def get_activity_history(
    days: int = Query(30, ge=7, le=365, description="Number of days to retrieve"),
    current_user: User = Depends(get_current_user),
    service: AnalyticsService = Depends(get_analytics_service)
):
    """
    Get daily activity history for the specified period.

    Parameters:
    - days: Number of days to retrieve (default: 30, max: 365)

    Returns daily breakdown of lessons completed and study time.
    """
    try:
        history = await service.get_activity_history(str(current_user.id), days)
        return history
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/skills")
async def get_skill_breakdown(
    current_user: User = Depends(get_current_user),
    service: AnalyticsService = Depends(get_analytics_service)
):
    """
    Get performance breakdown by skill type.

    Returns statistics for:
    - Speaking (speech practice sessions and scores)
    - Writing (submissions and grammar scores)
    - Vocabulary (word count and mastery levels)
    """
    try:
        skills = await service.get_skill_breakdown(str(current_user.id))
        return skills
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/achievements")
async def get_achievement_progress(
    current_user: User = Depends(get_current_user),
    service: AnalyticsService = Depends(get_analytics_service)
):
    """
    Get achievement progress and unlocked achievements.

    Returns:
    - List of unlocked achievements with unlock dates
    - Progress toward upcoming milestone achievements
    """
    try:
        achievements = await service.get_achievement_progress(str(current_user.id))
        return achievements
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/compare")
async def get_comparative_stats(
    language: str = Query(..., description="Language to compare stats for"),
    current_user: User = Depends(get_current_user),
    service: AnalyticsService = Depends(get_analytics_service)
):
    """
    Get user's performance compared to other learners.

    Parameters:
    - language: Language to compare (e.g., 'mandarin', 'vietnamese')

    Returns:
    - User's rank
    - Percentile ranking
    - Total users for comparison
    """
    try:
        comparison = await service.get_comparative_stats(str(current_user.id), language)
        return comparison
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/patterns")
async def get_study_patterns(
    current_user: User = Depends(get_current_user),
    service: AnalyticsService = Depends(get_analytics_service)
):
    """
    Analyze study patterns and habits.

    Returns:
    - Activity by day of week
    - Peak study time
    - Average session length
    - Most active day
    """
    try:
        patterns = await service.get_study_patterns(str(current_user.id))
        return patterns
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/dashboard")
async def get_complete_dashboard(
    language: Optional[str] = Query(None, description="Filter by language"),
    current_user: User = Depends(get_current_user),
    service: AnalyticsService = Depends(get_analytics_service)
):
    """
    Get complete dashboard data in a single request.

    This endpoint combines multiple analytics endpoints to reduce API calls.
    Useful for loading the main dashboard screen.

    Returns:
    - Overview statistics
    - Recent activity
    - Skill breakdown
    - Achievement progress
    - Study patterns
    """
    try:
        # Fetch all data in parallel
        overview = await service.get_user_overview(str(current_user.id))
        skills = await service.get_skill_breakdown(str(current_user.id))
        achievements = await service.get_achievement_progress(str(current_user.id))
        patterns = await service.get_study_patterns(str(current_user.id))

        dashboard = {
            "overview": overview,
            "skills": skills,
            "achievements": achievements,
            "patterns": patterns
        }

        # Add language-specific comparison if requested
        if language:
            comparison = await service.get_comparative_stats(str(current_user.id), language)
            dashboard["comparison"] = comparison

        return dashboard

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
