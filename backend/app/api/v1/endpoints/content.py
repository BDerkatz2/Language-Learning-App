"""Content generation endpoints - lessons, vocabulary, exercises"""

from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from app.core.database import get_db
from app.services.content_service import ContentService
from app.api.dependencies import get_current_user
from app.models.user import User
from app.core.language_config import LanguageConfig


router = APIRouter()


class LessonRequest(BaseModel):
    language: str
    level: str  # A1, A2, B1, B2, C1, C2
    topic: str
    focus: Optional[str] = None  # grammar, vocabulary, conversation


class VocabularyRequest(BaseModel):
    language: str
    topic: str
    level: str
    count: int = 20


class ExerciseRequest(BaseModel):
    language: str
    lesson_id: str
    exercise_type: str  # multiple_choice, fill_blank, translation, speaking


@router.post("/generate-lesson")
async def generate_lesson(
    request: LessonRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Generate AI-powered lesson content.
    
    Creates comprehensive lesson including:
    - Introduction and objectives
    - Grammar explanations
    - Vocabulary lists
    - Example sentences
    - Practice exercises
    - Cultural notes
    """
    try:
        service = ContentService(db)
        
        lesson = await service.generate_lesson(
            language=request.language,
            level=request.level,
            topic=request.topic,
            focus=request.focus
        )
        
        return lesson
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/lesson/{lesson_id}")
async def get_lesson(
    lesson_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get lesson content by ID"""
    try:
        service = ContentService(db)
        
        lesson = await service.get_lesson(lesson_id)
        
        if not lesson:
            raise HTTPException(status_code=404, detail="Lesson not found")
        
        return lesson
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/lessons/search")
async def search_lessons(
    language: str = Query(...),
    level: Optional[str] = None,
    topic: Optional[str] = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Search for lessons by language, level, and topic"""
    try:
        service = ContentService(db)
        
        lessons = await service.search_lessons(
            language=language,
            level=level,
            topic=topic,
            limit=limit,
            offset=offset
        )
        
        return {"lessons": lessons, "count": len(lessons)}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/vocabulary/generate")
async def generate_vocabulary(
    request: VocabularyRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Generate vocabulary set for a topic.
    
    Returns words with:
    - Translations
    - Example sentences
    - Pronunciation guides
    - Usage notes
    - Mnemonic aids
    """
    try:
        service = ContentService(db)
        
        vocab = await service.generate_vocabulary_set(
            language=request.language,
            topic=request.topic,
            level=request.level,
            count=request.count
        )
        
        return vocab
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/exercises/generate")
async def generate_exercises(
    request: ExerciseRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Generate practice exercises for a lesson.
    
    Exercise types:
    - multiple_choice: Multiple choice questions
    - fill_blank: Fill in the blank
    - translation: Translation practice
    - speaking: Speaking prompts
    - listening: Listening comprehension
    """
    try:
        service = ContentService(db)
        
        exercises = await service.generate_practice_exercises(
            language=request.language,
            lesson_id=request.lesson_id,
            exercise_type=request.exercise_type
        )
        
        return exercises
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/daily-challenge")
async def get_daily_challenge(
    language: str = Query(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get today's daily challenge.
    
    Returns a new challenge each day including:
    - Challenge type (vocabulary, grammar, speaking)
    - Questions/prompts
    - Difficulty level
    - XP reward
    """
    try:
        service = ContentService(db)
        
        challenge = await service.get_daily_challenge(
            user_id=str(current_user.id),
            language=language
        )
        
        return challenge
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/languages")
async def get_available_languages(
    current_user: User = Depends(get_current_user)
):
    """
    Get list of all available languages with support details.
    
    Returns language information including:
    - Language name and code
    - Support levels for each feature
    - Available content
    - TTS voices
    """
    languages = []
    
    for code in LanguageConfig.get_supported_languages():
        config = LanguageConfig.get_language_config(code)
        languages.append({
            "code": code,
            "name": config["name"],
            "speech_recognition": config["speech_recognition"].value,
            "pronunciation_assessment": config["pronunciation_assessment"].value,
            "tone_detection": config["tone_detection"].value,
            "text_analysis": config["text_analysis"].value,
            "content_generation": config["content_generation"].value,
            "tts_voices": config["tts_voices"],
            "formality_levels": config["formality_levels"]
        })
    
    return {"languages": languages, "total": len(languages)}


@router.get("/topics")
async def get_topics(
    language: str = Query(...),
    level: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get available topics for content generation.
    
    Returns topics organized by category:
    - Daily life
    - Travel
    - Business
    - Academic
    - Cultural
    """
    # This could be expanded to fetch from database
    topics = {
        "daily_life": ["greetings", "family", "food", "shopping", "weather"],
        "travel": ["transportation", "hotel", "directions", "airport", "sightseeing"],
        "business": ["meetings", "emails", "presentations", "negotiations", "networking"],
        "academic": ["studying", "research", "discussions", "writing", "exams"],
        "cultural": ["holidays", "traditions", "arts", "history", "customs"]
    }
    
    return {"topics": topics, "language": language}
