"""Tone detection endpoints for tonal and pitch accent languages"""

from typing import List, Optional
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.services.speech_service import SpeechService
from app.api.dependencies import get_current_user
from app.models.user import User
from app.core.language_config import LanguageConfig, FeatureSupport
from pydantic import BaseModel


router = APIRouter()


class ToneDetectionRequest(BaseModel):
    language: str
    reference_text: str
    expected_tones: Optional[List[str]] = None


class ToneDetectionResponse(BaseModel):
    success: bool
    tone_system_type: Optional[str] = None
    scope: Optional[str] = None
    recognized_text: Optional[str] = None
    reference_text: Optional[str] = None
    tone_analysis: Optional[dict] = None
    overall_accuracy: Optional[float] = None
    error: Optional[str] = None


class ToneSystemInfoResponse(BaseModel):
    language: str
    type: str
    description: str
    complexity: dict
    patterns: List[str]
    learning_difficulty: str


class NativeComparisonRequest(BaseModel):
    language: str
    reference_text: str


@router.post("/detect", response_model=ToneDetectionResponse)
async def detect_tone(
    audio_file: UploadFile = File(...),
    language: str = Query(..., description="Language code (e.g., zh-CN, vi-VN)"),
    reference_text: str = Query(..., description="Expected text/phrase"),
    expected_tones: Optional[str] = Query(None, description="Comma-separated tone values"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Detect and analyze tones in speech for tonal and pitch accent languages.
    
    Supports 35+ languages including:
    - Asian: Mandarin, Cantonese, Vietnamese, Thai, Lao, Burmese, Hmong, etc.
    - African: Yoruba, Igbo, Ewe, Luganda, Zulu, Hausa, etc.
    - Pitch Accent: Swedish, Norwegian, Serbo-Croatian, Lithuanian
    """
    # Validate language support
    is_valid, message = LanguageConfig.validate_language_request(
        language,
        "tone_detection",
        min_support_level=FeatureSupport.EXPERIMENTAL
    )
    
    if not is_valid:
        raise HTTPException(status_code=400, detail=message)
    
    # Validate audio file
    if not audio_file.content_type or not audio_file.content_type.startswith('audio/'):
        raise HTTPException(
            status_code=400,
            detail="Invalid file type. Please upload an audio file."
        )
    
    try:
        audio_data = await audio_file.read()
        speech_service = SpeechService(db)
        
        # Parse expected tones if provided
        tone_list = None
        if expected_tones:
            tone_list = [t.strip() for t in expected_tones.split(',')]
        
        result = await speech_service.detect_tone(
            audio_data=audio_data,
            language=language,
            reference_text=reference_text,
            expected_tones=tone_list
        )
        
        return ToneDetectionResponse(**result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/system-info/{language}", response_model=ToneSystemInfoResponse)
async def get_tone_system_info(
    language: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get detailed information about a language's tone system.
    
    Returns linguistic details including:
    - Tone type (lexical, grammatical, pitch accent)
    - Number of tones
    - Tone patterns
    - Sandhi complexity
    - Learning difficulty
    """
    speech_service = SpeechService(db)
    
    try:
        info = await speech_service.get_tone_system_info(language)
        
        if "error" in info:
            raise HTTPException(status_code=404, detail=info["error"])
        
        return ToneSystemInfoResponse(**info)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/compare-native")
async def compare_with_native(
    learner_audio: UploadFile = File(..., description="Learner's audio recording"),
    native_audio: UploadFile = File(..., description="Native speaker's audio"),
    language: str = Query(..., description="Language code"),
    reference_text: str = Query(..., description="Expected text/phrase"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Compare learner's tone production with a native speaker.
    
    Provides detailed feedback on:
    - Tone accuracy differences
    - Specific areas for improvement
    - Positive aspects
    - Practice recommendations
    """
    # Validate language support
    if not LanguageConfig.supports_tones(language):
        raise HTTPException(
            status_code=400,
            detail=f"{language} is not a tonal or pitch accent language"
        )
    
    try:
        learner_data = await learner_audio.read()
        native_data = await native_audio.read()
        
        speech_service = SpeechService(db)
        
        comparison = await speech_service.compare_with_native(
            learner_audio=learner_data,
            native_audio=native_data,
            language=language,
            reference_text=reference_text
        )
        
        return comparison
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/supported-languages")
async def get_supported_tonal_languages(
    current_user: User = Depends(get_current_user)
):
    """
    Get list of all languages that support tone detection.
    
    Returns languages grouped by:
    - Tonal languages (lexical/grammatical)
    - Pitch accent languages
    - Support level (FULL, PARTIAL, EXPERIMENTAL)
    """
    from app.core.language_config import ToneSystemType
    
    lexical_langs = LanguageConfig.get_languages_by_tone_type(ToneSystemType.LEXICAL)
    pitch_accent_langs = LanguageConfig.get_languages_by_tone_type(ToneSystemType.PITCH_ACCENT)
    
    result = {
        "lexical_tonal_languages": [],
        "pitch_accent_languages": []
    }
    
    for code in lexical_langs:
        config = LanguageConfig.get_language_config(code)
        result["lexical_tonal_languages"].append({
            "code": code,
            "name": config["name"],
            "support_level": config["tone_detection"].value,
            "number_of_tones": config["tone_system"].number_of_tones,
            "has_sandhi": config["tone_system"].has_tone_sandhi
        })
    
    for code in pitch_accent_langs:
        config = LanguageConfig.get_language_config(code)
        result["pitch_accent_languages"].append({
            "code": code,
            "name": config["name"],
            "support_level": config["tone_detection"].value,
            "accent_types": config["tone_system"].number_of_tones
        })
    
    return result


@router.get("/languages-with-sandhi")
async def get_languages_with_tone_sandhi(
    current_user: User = Depends(get_current_user)
):
    """
    Get list of languages that have tone sandhi (contextual tone changes).
    
    Useful for selecting practice material that requires understanding
    of how tones change in connected speech.
    """
    from app.services.tone_detection_service import ToneDetectionService
    
    sandhi_langs = ToneDetectionService.get_languages_with_tone_sandhi()
    
    result = []
    for code in sandhi_langs:
        config = LanguageConfig.get_language_config(code)
        tone_system = config["tone_system"]
        result.append({
            "code": code,
            "name": config["name"],
            "sandhi_complexity": tone_system.sandhi_complexity,
            "notes": tone_system.notes
        })
    
    return {"languages_with_sandhi": result}
