"""Content generation API endpoints"""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime
from app.core.database import get_db
from app.core.config import settings
from app.services.content_generation_service import ContentGenerationService
from app.services.spaced_repetition_service import SpacedRepetitionService
from app.api.dependencies import get_current_user
from app.models.user import User
from app.models.spaced_repetition import DailyChallenge, GeneratedLesson

router = APIRouter()


# Request/Response models
class GenerateChallengeRequest(BaseModel):
    language: str
    difficulty: Optional[str] = "auto"


class GenerateLessonRequest(BaseModel):
    language: str
    topic: Optional[str] = None
    focus_skills: Optional[List[str]] = None


class GeneratePracticeRequest(BaseModel):
    language: str
    skill_type: str
    count: int = 10


class RecordReviewRequest(BaseModel):
    item_id: str
    quality: int  # 0-5
    time_spent_seconds: int


class AddReviewItemRequest(BaseModel):
    language: str
    item_type: str
    content: str
    translation: str
    context: Optional[str] = None
    metadata: Optional[dict] = None


@router.post("/challenge/daily")
async def generate_daily_challenge(
    request: GenerateChallengeRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Generate personalized daily challenge"""

    service = ContentGenerationService(db, settings.ANTHROPIC_API_KEY)

    try:
        challenge_data = await service.generate_daily_challenge(
            user_id=current_user.id,
            language=request.language,
            difficulty=request.difficulty
        )

        # Save to database
        challenge = DailyChallenge(
            user_id=current_user.id,
            language=request.language,
            title=challenge_data["title"],
            description=challenge_data.get("description"),
            difficulty=challenge_data["difficulty"],
            challenge_data=challenge_data,
            expires_at=datetime.fromisoformat(challenge_data["expires_at"])
        )
        db.add(challenge)
        await db.commit()
        await db.refresh(challenge)

        return {
            "challenge_id": challenge.id,
            "data": challenge_data
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate challenge: {str(e)}")


@router.get("/challenge/today")
async def get_today_challenge(
    language: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get today's challenge (generate if doesn't exist)"""
    from sqlalchemy import select, and_
    from datetime import datetime

    # Check if challenge exists for today
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)

    result = await db.execute(
        select(DailyChallenge).where(
            and_(
                DailyChallenge.user_id == current_user.id,
                DailyChallenge.language == language,
                DailyChallenge.generated_at >= today_start,
                DailyChallenge.expires_at > datetime.utcnow()
            )
        ).order_by(DailyChallenge.generated_at.desc())
    )

    challenge = result.scalar_one_or_none()

    if not challenge:
        # Generate new challenge
        service = ContentGenerationService(db, settings.ANTHROPIC_API_KEY)
        challenge_data = await service.generate_daily_challenge(
            user_id=current_user.id,
            language=language,
            difficulty="auto"
        )

        challenge = DailyChallenge(
            user_id=current_user.id,
            language=language,
            title=challenge_data["title"],
            description=challenge_data.get("description"),
            difficulty=challenge_data["difficulty"],
            challenge_data=challenge_data,
            expires_at=datetime.fromisoformat(challenge_data["expires_at"])
        )
        db.add(challenge)
        await db.commit()
        await db.refresh(challenge)

    return {
        "challenge_id": challenge.id,
        "data": challenge.challenge_data,
        "is_completed": challenge.completed_at is not None
    }


@router.post("/lesson/generate")
async def generate_personalized_lesson(
    request: GenerateLessonRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Generate adaptive personalized lesson"""

    service = ContentGenerationService(db, settings.ANTHROPIC_API_KEY)

    try:
        lesson_data = await service.generate_personalized_lesson(
            user_id=current_user.id,
            language=request.language,
            topic=request.topic,
            focus_skills=request.focus_skills
        )

        # Save to database
        lesson = GeneratedLesson(
            user_id=current_user.id,
            language=request.language,
            title=lesson_data.get("title", "Personalized Lesson"),
            topic=request.topic,
            difficulty=lesson_data.get("difficulty", "intermediate"),
            lesson_data=lesson_data,
            focus_skills=request.focus_skills
        )
        db.add(lesson)
        await db.commit()
        await db.refresh(lesson)

        return {
            "lesson_id": lesson.id,
            "data": lesson_data
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate lesson: {str(e)}")


@router.post("/practice/generate")
async def generate_practice_set(
    request: GeneratePracticeRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Generate personalized practice exercises with spaced repetition"""

    service = ContentGenerationService(db, settings.ANTHROPIC_API_KEY)

    try:
        exercises = await service.generate_practice_set(
            user_id=current_user.id,
            language=request.language,
            skill_type=request.skill_type,
            count=request.count
        )

        return {
            "exercises": exercises,
            "count": len(exercises)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate practice: {str(e)}")


@router.get("/srs/due")
async def get_due_reviews(
    language: Optional[str] = None,
    limit: int = 20,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get items due for spaced repetition review"""

    service = SpacedRepetitionService(db)

    items = await service.get_due_items(
        user_id=current_user.id,
        language=language,
        limit=limit
    )

    return {
        "items": [
            {
                "id": item.id,
                "language": item.language,
                "type": item.item_type,
                "content": item.content,
                "translation": item.translation,
                "context": item.context,
                "metadata": item.metadata,
                "review_count": item.review_count,
                "next_review": item.next_review.isoformat()
            }
            for item in items
        ],
        "count": len(items)
    }


@router.post("/srs/review")
async def record_review(
    request: RecordReviewRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Record a spaced repetition review"""

    service = SpacedRepetitionService(db)

    try:
        item = await service.record_review(
            item_id=request.item_id,
            user_id=current_user.id,
            quality=request.quality,
            time_spent_seconds=request.time_spent_seconds
        )

        return {
            "next_review": item.next_review.isoformat(),
            "interval_days": item.interval,
            "ease_factor": item.ease_factor,
            "consecutive_correct": item.consecutive_correct
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/srs/add")
async def add_review_item(
    request: AddReviewItemRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Add item to spaced repetition system"""

    service = SpacedRepetitionService(db)

    item = await service.add_item(
        user_id=current_user.id,
        language=request.language,
        item_type=request.item_type,
        content=request.content,
        translation=request.translation,
        context=request.context,
        metadata=request.metadata
    )

    return {
        "item_id": item.id,
        "next_review": item.next_review.isoformat()
    }


@router.get("/srs/stats")
async def get_srs_stats(
    language: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get spaced repetition statistics"""

    service = SpacedRepetitionService(db)

    stats = await service.get_review_stats(
        user_id=current_user.id,
        language=language
    )

    return stats


@router.get("/srs/upcoming")
async def get_upcoming_reviews(
    days: int = 7,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get count of upcoming reviews for next N days"""

    service = SpacedRepetitionService(db)

    upcoming = await service.get_upcoming_reviews(
        user_id=current_user.id,
        days=days
    )

    return {"upcoming_reviews": upcoming}


@router.post("/srs/optimize")
async def optimize_schedule(
    daily_target: int = 20,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Optimize review schedule to maintain daily target"""

    service = SpacedRepetitionService(db)

    result = await service.optimize_schedule(
        user_id=current_user.id,
        daily_review_target=daily_target
    )

    return result
