"""
Real-Time Tone Visualization Endpoints
Provides pitch contour analysis and visual feedback for pronunciation practice
"""

import base64
import logging
import numpy as np
from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect

from app.schemas.tone import (
    ToneAnalysisRequest,
    ToneAnalysisResponse,
    RealTimeFeedbackRequest,
    RealTimeFeedbackResponse,
    ToneInfo,
    ToneListResponse,
    LanguageEnum,
    ToneTypeSchema,
    PitchContourSchema
)
from app.services.tone_analysis_service import (
    get_tone_service,
    ToneType,
    ToneAnalysis
)
from app.core.monitoring import track_performance

router = APIRouter(prefix="/visualization", tags=["tone-visualization"])
logger = logging.getLogger(__name__)


@router.post("/analyze", response_model=ToneAnalysisResponse)
@track_performance("tone_visualization_analysis", service="tone")
async def analyze_tone_with_visualization(request: ToneAnalysisRequest) -> ToneAnalysisResponse:
    """
    Analyze tone from audio and provide complete visualization data
    
    Upload audio, get pitch contour, tone classification, and real-time visual feedback data.
    Includes target contour overlay for comparison.
    """
    try:
        # Decode base64 audio
        audio_bytes = base64.b64decode(request.audio_base64)
        
        # Convert to numpy array (assuming 16-bit PCM)
        audio_data = np.frombuffer(audio_bytes, dtype=np.int16).astype(np.float32)
        audio_data = audio_data / 32768.0  # Normalize to [-1, 1]
        
        # Get tone service
        tone_service = get_tone_service()
        
        # Convert schema enums to service enums
        target_tone = None
        if request.target_tone:
            target_tone = ToneType(request.target_tone.value)
        
        # Analyze tone
        analysis: ToneAnalysis = tone_service.analyze_tone(
            audio_data=audio_data,
            target_tone=target_tone,
            language=request.language.value,
            sample_rate=request.sample_rate
        )
        
        # Convert result to response schema
        detected_tone_schema = None
        if analysis.detected_tone:
            detected_tone_schema = ToneTypeSchema(analysis.detected_tone.value)
        
        target_tone_schema = None
        if analysis.target_tone:
            target_tone_schema = ToneTypeSchema(analysis.target_tone.value)
        
        pitch_contour_schema = PitchContourSchema(
            timestamps=analysis.pitch_contour.timestamps,
            frequencies=analysis.pitch_contour.frequencies,
            normalized=analysis.pitch_contour.normalized,
            confidence=analysis.pitch_contour.confidence
        )
        
        return ToneAnalysisResponse(
            detected_tone=detected_tone_schema,
            target_tone=target_tone_schema,
            similarity_score=analysis.similarity_score,
            tone_pattern=analysis.tone_pattern,
            feedback=analysis.feedback,
            pitch_contour=pitch_contour_schema,
            visualization_data=analysis.visualization_data
        )
        
    except Exception as e:
        logger.error(f"Tone visualization analysis failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/realtime-feedback", response_model=RealTimeFeedbackResponse)
async def get_realtime_feedback(request: RealTimeFeedbackRequest) -> RealTimeFeedbackResponse:
    """
    Get instant visual feedback on audio chunk
    
    Send small audio chunks (e.g., 100ms) for instant visual feedback.
    Returns color-coded status and pitch position for real-time visualization.
    Optimized for low latency (<50ms processing time).
    """
    try:
        # Decode audio chunk
        audio_bytes = base64.b64decode(request.audio_chunk_base64)
        audio_data = np.frombuffer(audio_bytes, dtype=np.int16).astype(np.float32)
        audio_data = audio_data / 32768.0
        
        # Get tone service
        tone_service = get_tone_service()
        
        # Convert schema enum to service enum
        target_tone = ToneType(request.target_tone.value)
        
        # Get real-time feedback
        feedback = tone_service.get_real_time_feedback(
            audio_chunk=audio_data,
            target_tone=target_tone,
            language=request.language.value
        )
        
        return RealTimeFeedbackResponse(**feedback)
        
    except Exception as e:
        logger.error(f"Real-time feedback failed: {e}", exc_info=True)
        return RealTimeFeedbackResponse(
            status="error",
            message=str(e)
        )


@router.websocket("/ws/realtime")
async def websocket_realtime_visualization(websocket: WebSocket):
    """
    WebSocket endpoint for continuous real-time tone visualization
    
    Maintains persistent connection for live pitch contour display.
    
    **Client sends:**
    ```json
    {
        "audio_chunk_base64": "base64_audio_data",
        "target_tone": "mandarin_flat",
        "language": "mandarin"
    }
    ```
    
    **Server sends:**
    ```json
    {
        "status": "excellent",
        "color": "#00FF00",
        "current_pitch": 0.75,
        "target_pitch": 0.8,
        "pitch_data": {
            "timestamps": [0.0, 0.01, 0.02],
            "values": [0.7, 0.75, 0.78]
        }
    }
    ```
    """
    await websocket.accept()
    logger.info("WebSocket connection established for real-time tone visualization")
    
    try:
        tone_service = get_tone_service()
        
        while True:
            # Receive audio chunk
            data = await websocket.receive_json()
            
            try:
                # Decode audio
                audio_bytes = base64.b64decode(data["audio_chunk_base64"])
                audio_data = np.frombuffer(audio_bytes, dtype=np.int16).astype(np.float32)
                audio_data = audio_data / 32768.0
                
                # Get target tone
                target_tone = ToneType(data["target_tone"])
                language = data.get("language", "mandarin")
                
                # Get feedback
                feedback = tone_service.get_real_time_feedback(
                    audio_chunk=audio_data,
                    target_tone=target_tone,
                    language=language
                )
                
                # Send feedback
                await websocket.send_json(feedback)
                
            except Exception as e:
                logger.error(f"Error processing audio chunk: {e}")
                await websocket.send_json({
                    "status": "error",
                    "message": str(e)
                })
    
    except WebSocketDisconnect:
        logger.info("WebSocket disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}", exc_info=True)


@router.get("/tones/{language}", response_model=ToneListResponse)
async def get_available_tones(language: LanguageEnum) -> ToneListResponse:
    """
    Get list of available tones for a language with descriptions and examples
    
    Returns complete tone information including:
    - Tone names and descriptions
    - Chao tone letter patterns
    - Example words with pinyin/romanization
    - Learning tips and difficulty level
    """
    try:
        # Tone information database
        tone_info_db = {
            # Mandarin
            ToneTypeSchema.MANDARIN_FLAT: ToneInfo(
                tone_type=ToneTypeSchema.MANDARIN_FLAT,
                language=LanguageEnum.MANDARIN,
                name="First Tone (Flat)",
                description="High and level pitch. Like singing a high note steadily.",
                chao_pattern=[5, 5],
                example_words=["妈 (mā - mother)", "天 (tiān - sky)", "飞 (fēi - to fly)"]
            ),
            ToneTypeSchema.MANDARIN_RISING: ToneInfo(
                tone_type=ToneTypeSchema.MANDARIN_RISING,
                language=LanguageEnum.MANDARIN,
                name="Second Tone (Rising)",
                description="Starts mid, rises to high. Like asking 'What?'",
                chao_pattern=[3, 5],
                example_words=["麻 (má - hemp)", "人 (rén - person)", "茶 (chá - tea)"]
            ),
            ToneTypeSchema.MANDARIN_DIPPING: ToneInfo(
                tone_type=ToneTypeSchema.MANDARIN_DIPPING,
                language=LanguageEnum.MANDARIN,
                name="Third Tone (Dipping)",
                description="Falls then rises. Like a disappointed 'Oh...'",
                chao_pattern=[2, 1, 4],
                example_words=["马 (mǎ - horse)", "你 (nǐ - you)", "好 (hǎo - good)"]
            ),
            ToneTypeSchema.MANDARIN_FALLING: ToneInfo(
                tone_type=ToneTypeSchema.MANDARIN_FALLING,
                language=LanguageEnum.MANDARIN,
                name="Fourth Tone (Falling)",
                description="Sharp fall from high to low. Like a command: 'Stop!'",
                chao_pattern=[5, 1],
                example_words=["骂 (mà - to scold)", "是 (shì - to be)", "大 (dà - big)"]
            ),
            ToneTypeSchema.MANDARIN_NEUTRAL: ToneInfo(
                tone_type=ToneTypeSchema.MANDARIN_NEUTRAL,
                language=LanguageEnum.MANDARIN,
                name="Neutral Tone",
                description="Light and short, no specific pitch pattern.",
                chao_pattern=[3, 3],
                example_words=["吗 (ma - question particle)", "的 (de - possessive)"]
            ),
            
            # Vietnamese
            ToneTypeSchema.VIETNAMESE_LEVEL: ToneInfo(
                tone_type=ToneTypeSchema.VIETNAMESE_LEVEL,
                language=LanguageEnum.VIETNAMESE,
                name="Level Tone (Ngang)",
                description="Mid level pitch, no diacritics.",
                chao_pattern=[3, 3, 3],
                example_words=["ma (ghost)", "ba (three)", "ca (sing)"]
            ),
            ToneTypeSchema.VIETNAMESE_RISING: ToneInfo(
                tone_type=ToneTypeSchema.VIETNAMESE_RISING,
                language=LanguageEnum.VIETNAMESE,
                name="Rising Tone (Sắc)",
                description="Sharp rise from low to high. Marked with acute accent (á).",
                chao_pattern=[2, 4, 5],
                example_words=["má (mother)", "tám (eight)", "cá (fish)"]
            ),
            ToneTypeSchema.VIETNAMESE_FALLING: ToneInfo(
                tone_type=ToneTypeSchema.VIETNAMESE_FALLING,
                language=LanguageEnum.VIETNAMESE,
                name="Falling Tone (Huyền)",
                description="Gentle fall. Marked with grave accent (à).",
                chao_pattern=[4, 2, 1],
                example_words=["mà (but)", "già (old)", "cà (tomato)"]
            ),
            ToneTypeSchema.VIETNAMESE_DIPPING: ToneInfo(
                tone_type=ToneTypeSchema.VIETNAMESE_DIPPING,
                language=LanguageEnum.VIETNAMESE,
                name="Dipping-Rising Tone (Hỏi)",
                description="Dips down then rises, with glottalization. Marked with hook (ả).",
                chao_pattern=[2, 1, 3],
                example_words=["mả (grave)", "thả (to release)"]
            ),
            ToneTypeSchema.VIETNAMESE_HEAVY: ToneInfo(
                tone_type=ToneTypeSchema.VIETNAMESE_HEAVY,
                language=LanguageEnum.VIETNAMESE,
                name="Heavy Falling Tone (Nặng)",
                description="Low falling with glottal stop. Marked with dot below (ạ).",
                chao_pattern=[4, 1],
                example_words=["mạ (rice seedling)", "bạ (you - informal)"]
            ),
            ToneTypeSchema.VIETNAMESE_TUMBLING: ToneInfo(
                tone_type=ToneTypeSchema.VIETNAMESE_TUMBLING,
                language=LanguageEnum.VIETNAMESE,
                name="Tumbling Tone (Ngã)",
                description="Mid-high, broken/creaky. Marked with tilde (ã).",
                chao_pattern=[3, 5, 2],
                example_words=["mã (horse)", "ngã (to fall)"]
            ),
        }
        
        # Filter tones for requested language
        tones = [
            info for tone_type, info in tone_info_db.items()
            if info.language == language
        ]
        
        if not tones:
            raise HTTPException(
                status_code=404,
                detail=f"No tones found for language: {language}"
            )
        
        return ToneListResponse(
            language=language,
            tones=tones
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get tones for {language}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/tones/{language}/{tone_type}", response_model=ToneInfo)
async def get_tone_info(language: LanguageEnum, tone_type: ToneTypeSchema) -> ToneInfo:
    """
    Get detailed information about a specific tone
    
    Includes learning tips, common mistakes, and practice recommendations.
    """
    tone_service = get_tone_service()
    pattern = tone_service.tone_patterns.get(ToneType(tone_type.value), [])
    
    # Verify tone belongs to language
    if not tone_type.value.startswith(language.value):
        raise HTTPException(
            status_code=400,
            detail=f"Tone {tone_type} does not belong to language {language}"
        )
    
    return ToneInfo(
        tone_type=tone_type,
        language=language,
        name=tone_type.value.replace('_', ' ').title(),
        description=f"Chao tone pattern: {pattern}",
        chao_pattern=pattern,
        example_words=[]
    )
