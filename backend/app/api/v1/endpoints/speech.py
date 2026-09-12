from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.speech import (
    SpeechAnalysisRequest,
    SpeechAnalysisResponse,
    ToneDetectionResponse,
    PronunciationFeedback
)
from app.services.speech_service import SpeechService
from app.api.dependencies import get_current_user
from app.models.user import User
from app.core.docs import (
    speech_examples,
    responses_401_unauthorized,
    responses_422_validation_error,
    responses_500_server_error
)

router = APIRouter()


@router.post(
    "/analyze",
    response_model=SpeechAnalysisResponse,
    responses={
        200: {
            "description": "Speech analysis completed successfully",
            "content": {"application/json": {"example": speech_examples["analyze_response"]}}
        },
        400: {
            "description": "Invalid audio file or parameters",
            "content": {"application/json": {"examples": {
                "invalid_file": {"value": {"detail": "Invalid file type. Please upload an audio file."}},
                "empty_audio": {"value": {"detail": "Audio file is empty or corrupted"}},
                "unsupported_format": {"value": {"detail": "Audio format not supported. Use WAV, MP3, or M4A"}}
            }}}
        },
        401: responses_401_unauthorized,
        422: responses_422_validation_error,
        500: responses_500_server_error
    },
    summary="Analyze speech pronunciation and fluency",
    description="Comprehensive speech analysis with pronunciation scoring. Supports WAV, MP3, M4A. Returns overall score, pronunciation/accuracy/fluency scores, word-level errors, and feedback."
)
async def analyze_speech(
    audio_file: UploadFile = File(..., description="Audio file containing speech to analyze"),
    target_language: str = "en-US",
    expected_text: str = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Analyze speech audio for pronunciation, accuracy, and fluency"""
    speech_service = SpeechService(db)

    # Validate audio file
    if not audio_file.content_type.startswith('audio/'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file type. Please upload an audio file."
        )

    # Read audio data
    audio_data = await audio_file.read()

    # Analyze speech
    analysis = await speech_service.analyze_speech(
        audio_data=audio_data,
        user_id=current_user.id,
        target_language=target_language,
        expected_text=expected_text
    )

    return analysis


@router.post(
    "/tone-detect",
    response_model=ToneDetectionResponse,
    responses={
        200: {
            "description": "Tone detection completed successfully",
            "content": {"application/json": {"example": speech_examples["tone_detect_response"]}}
        },
        400: {
            "description": "Invalid language or parameters",
            "content": {"application/json": {"example": {"detail": "Language zh-CN is not supported for tone detection"}}}
        },
        401: responses_401_unauthorized,
        422: responses_422_validation_error,
        500: responses_500_server_error
    },
    summary="Detect tones in tonal languages",
    description="Advanced tone detection for Mandarin (zh-CN), Cantonese (yue-CN), Vietnamese (vi-VN), Thai (th-TH). Returns syllable-level analysis with pitch contours and accuracy scores."
)
async def detect_tones(
    audio_file: UploadFile = File(..., description="Audio file with tonal speech"),
    language: str = "zh-CN",
    expected_tones: str = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Detect and analyze tones in speech for tonal languages"""
    speech_service = SpeechService(db)

    # Validate tonal language
    supported_tonal_languages = ["zh-CN", "yue-CN", "vi-VN", "th-TH"]
    if language not in supported_tonal_languages:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Language {language} is not supported for tone detection. Supported: {', '.join(supported_tonal_languages)}"
        )

    audio_data = await audio_file.read()

    tone_analysis = await speech_service.detect_tones(
        audio_data=audio_data,
        user_id=current_user.id,
        language=language,
        expected_tones=expected_tones
    )

    return tone_analysis


@router.post("/pronunciation", response_model=PronunciationFeedback)
async def get_pronunciation_feedback(
    audio_file: UploadFile = File(...),
    text: str = None,
    language: str = "en-US",
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get detailed pronunciation feedback with phoneme-level analysis
    """
    speech_service = SpeechService(db)

    audio_data = await audio_file.read()

    feedback = await speech_service.get_pronunciation_feedback(
        audio_data=audio_data,
        user_id=current_user.id,
        text=text,
        language=language
    )

    return feedback


@router.post("/calibrate")
async def calibrate_voice(
    audio_samples: list[UploadFile] = File(...),
    language: str = "en-US",
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Calibrate voice profile for improved accuracy
    Requires 3-5 audio samples of the user speaking
    """
    speech_service = SpeechService(db)

    if len(audio_samples) < 3:
        raise HTTPException(
            status_code=400,
            detail="At least 3 audio samples are required for calibration"
        )

    # Process audio samples
    samples_data = []
    for sample in audio_samples:
        data = await sample.read()
        samples_data.append(data)

    calibration_result = await speech_service.calibrate_voice(
        user_id=current_user.id,
        audio_samples=samples_data,
        language=language
    )

    return calibration_result
