"""Writing analysis and feedback endpoints"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from app.core.database import get_db
from app.services.writing_service import WritingService
from app.api.dependencies import get_current_user
from app.models.user import User


router = APIRouter()


class WritingSubmission(BaseModel):
    text: str
    language: str
    focus: Optional[str] = None  # grammar, vocabulary, style, etc.


class TranslationComparison(BaseModel):
    learner_translation: str
    reference_translation: str
    source_language: str
    target_language: str


@router.post("/analyze")
async def analyze_writing(
    submission: WritingSubmission,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Analyze writing for grammar, vocabulary, style, and cultural appropriateness.
    
    Provides:
    - Error corrections with explanations
    - Vocabulary suggestions
    - Style improvements
    - Cultural context notes
    - Overall score
    """
    try:
        writing_service = WritingService(db)
        
        result = await writing_service.analyze_writing(
            user_id=str(current_user.id),
            text=submission.text,
            language=submission.language,
            focus=submission.focus
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/suggestions")
async def get_suggestions(
    submission: WritingSubmission,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get focused suggestions for specific aspects of writing.
    
    Focus options:
    - grammar: Grammar corrections only
    - vocabulary: Word choice and vocabulary enhancement
    - style: Writing style and flow improvements
    - formality: Adjust formality level
    """
    try:
        writing_service = WritingService(db)
        
        suggestions = await writing_service.get_writing_suggestions(
            text=submission.text,
            language=submission.language,
            focus=submission.focus or "all"
        )
        
        return suggestions
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/compare-translation")
async def compare_translation(
    comparison: TranslationComparison,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Compare learner's translation with a reference translation.
    
    Provides:
    - Accuracy assessment
    - Alternative translations
    - Common mistakes
    - Cultural context differences
    """
    try:
        writing_service = WritingService(db)
        
        result = await writing_service.compare_translations(
            learner_translation=comparison.learner_translation,
            reference_translation=comparison.reference_translation,
            source_language=comparison.source_language,
            target_language=comparison.target_language
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history")
async def get_writing_history(
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    language: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get user's writing submission history"""
    try:
        writing_service = WritingService(db)
        
        history = await writing_service.get_user_history(
            user_id=str(current_user.id),
            limit=limit,
            offset=offset,
            language=language
        )
        
        return history
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats")
async def get_writing_stats(
    language: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get user's writing statistics and progress.
    
    Returns:
    - Total submissions
    - Average score
    - Improvement over time
    - Common error patterns
    - Strengths and weaknesses
    """
    try:
        writing_service = WritingService(db)
        
        stats = await writing_service.get_user_stats(
            user_id=str(current_user.id),
            language=language
        )
        
        return stats
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
