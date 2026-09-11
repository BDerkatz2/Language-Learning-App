"""Onboarding API endpoints"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.schemas.onboarding import OnboardingCompleteRequest
from app.services.onboarding_service import OnboardingService
from app.api.dependencies import get_current_user
from app.models.user import User

router = APIRouter()


@router.post("/complete")
async def complete_onboarding(
    request: OnboardingCompleteRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Complete onboarding and save user preferences"""
    service = OnboardingService(db)

    try:
        await service.complete_onboarding(
            user_id=current_user.id,
            language=request.language,
            proficiency_level=request.proficiency_level,
            learning_goals=request.learning_goals
        )

        return {"message": "Onboarding completed successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/languages")
async def get_available_languages():
    """Get list of all supported languages"""
    from app.core.language_config import LanguageConfig

    languages = LanguageConfig.get_supported_languages()

    # Format for frontend consumption
    formatted_languages = []
    for code, config in languages.items():
        formatted_languages.append({
            "code": code,
            "name": config["name"],
            "nativeName": config.get("native_name", config["name"]),
            "hasFullSupport": (
                config["speech_recognition"].name == "FULL" and
                config["text_analysis"].name == "FULL"
            ),
            "features": {
                "speechRecognition": config["speech_recognition"].name,
                "pronunciationAssessment": config["pronunciation_assessment"].name,
                "toneDetection": config["tone_detection"].name,
                "textAnalysis": config["text_analysis"].name,
                "contentGeneration": config["content_generation"].name,
            }
        })

    return formatted_languages
