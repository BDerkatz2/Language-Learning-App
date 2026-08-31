"""
Pydantic schemas for tone analysis and visualization
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from enum import Enum


class LanguageEnum(str, Enum):
    """Supported tonal languages"""
    MANDARIN = "mandarin"
    VIETNAMESE = "vietnamese"
    THAI = "thai"
    CANTONESE = "cantonese"


class ToneTypeSchema(str, Enum):
    """Tone types for API"""
    # Mandarin
    MANDARIN_FLAT = "mandarin_flat"
    MANDARIN_RISING = "mandarin_rising"
    MANDARIN_DIPPING = "mandarin_dipping"
    MANDARIN_FALLING = "mandarin_falling"
    MANDARIN_NEUTRAL = "mandarin_neutral"
    
    # Vietnamese
    VIETNAMESE_LEVEL = "vietnamese_level"
    VIETNAMESE_RISING = "vietnamese_rising"
    VIETNAMESE_FALLING = "vietnamese_falling"
    VIETNAMESE_DIPPING = "vietnamese_dipping"
    VIETNAMESE_HEAVY = "vietnamese_heavy"
    VIETNAMESE_TUMBLING = "vietnamese_tumbling"
    
    # Thai
    THAI_MID = "thai_mid"
    THAI_LOW = "thai_low"
    THAI_FALLING = "thai_falling"
    THAI_HIGH = "thai_high"
    THAI_RISING = "thai_rising"
    
    # Cantonese
    CANTONESE_HIGH_LEVEL = "cantonese_high_level"
    CANTONESE_HIGH_RISING = "cantonese_high_rising"
    CANTONESE_MID_LEVEL = "cantonese_mid_level"
    CANTONESE_LOW_FALLING = "cantonese_low_falling"
    CANTONESE_LOW_RISING = "cantonese_low_rising"
    CANTONESE_LOW_LEVEL = "cantonese_low_level"


class PitchContourSchema(BaseModel):
    """Pitch contour data for visualization"""
    timestamps: List[float] = Field(..., description="Time points in seconds")
    frequencies: List[float] = Field(..., description="Pitch frequency in Hz")
    normalized: List[float] = Field(..., description="Normalized pitch (0-1)")
    confidence: List[float] = Field(..., description="Confidence scores")


class ToneAnalysisRequest(BaseModel):
    """Request for tone analysis"""
    audio_base64: str = Field(..., description="Base64-encoded audio data (WAV/PCM)")
    target_tone: Optional[ToneTypeSchema] = Field(None, description="Expected tone for practice")
    language: LanguageEnum = Field(LanguageEnum.MANDARIN, description="Target language")
    sample_rate: int = Field(16000, description="Audio sample rate in Hz")


class ToneAnalysisResponse(BaseModel):
    """Response with tone analysis results"""
    detected_tone: Optional[ToneTypeSchema] = Field(None, description="Detected tone type")
    target_tone: Optional[ToneTypeSchema] = Field(None, description="Target tone")
    similarity_score: float = Field(..., description="Similarity score (0-100)")
    tone_pattern: List[int] = Field(..., description="Chao tone letters (1-5)")
    feedback: str = Field(..., description="Human-readable feedback")
    pitch_contour: PitchContourSchema = Field(..., description="Pitch contour data")
    visualization_data: Dict = Field(..., description="Data for visualization")


class RealTimeFeedbackRequest(BaseModel):
    """Request for real-time tone feedback"""
    audio_chunk_base64: str = Field(..., description="Small audio chunk (base64)")
    target_tone: ToneTypeSchema = Field(..., description="Target tone for practice")
    language: LanguageEnum = Field(LanguageEnum.MANDARIN, description="Target language")


class RealTimeFeedbackResponse(BaseModel):
    """Real-time feedback response"""
    status: str = Field(..., description="Status: listening, excellent, good, okay, off, error")
    color: Optional[str] = Field(None, description="Color code for visual feedback")
    current_pitch: Optional[float] = Field(None, description="Current normalized pitch")
    target_pitch: Optional[float] = Field(None, description="Target normalized pitch")
    message: Optional[str] = Field(None, description="Status message")
    pitch_data: Optional[Dict] = Field(None, description="Pitch data for visualization")


class ToneInfo(BaseModel):
    """Information about a specific tone"""
    tone_type: ToneTypeSchema
    language: LanguageEnum
    name: str = Field(..., description="Readable name")
    description: str = Field(..., description="Tone description")
    chao_pattern: List[int] = Field(..., description="Chao tone letters")
    example_words: List[str] = Field(default_factory=list, description="Example words")
    audio_url: Optional[str] = Field(None, description="URL to example audio")


class ToneListResponse(BaseModel):
    """List of available tones for a language"""
    language: LanguageEnum
    tones: List[ToneInfo]


class TonePracticeSession(BaseModel):
    """Tone practice session configuration"""
    language: LanguageEnum
    target_tones: List[ToneTypeSchema] = Field(..., description="Tones to practice")
    difficulty: str = Field("beginner", description="beginner, intermediate, advanced")
    duration_seconds: int = Field(300, description="Session duration")


class TonePracticeResult(BaseModel):
    """Results from a practice session"""
    session_id: str
    attempts: int
    correct: int
    accuracy: float = Field(..., description="Percentage correct")
    average_similarity: float = Field(..., description="Average similarity score")
    tone_scores: Dict[str, float] = Field(..., description="Score per tone")
    improvement_areas: List[str] = Field(..., description="Suggestions for improvement")
