from pydantic import BaseModel
from typing import Optional, List, Dict
from datetime import datetime


class SpeechAnalysisRequest(BaseModel):
    target_language: str = "en-US"
    expected_text: Optional[str] = None


class WordDetail(BaseModel):
    word: str
    accuracy_score: float
    error_type: Optional[str] = None


class SpeechAnalysisResponse(BaseModel):
    success: bool
    recognized_text: Optional[str] = None
    accuracy_score: Optional[float] = None
    pronunciation_score: Optional[float] = None
    fluency_score: Optional[float] = None
    completeness_score: Optional[float] = None
    word_level_details: Optional[List[WordDetail]] = None
    feedback: Optional[str] = None
    error: Optional[str] = None


class ToneAnalysis(BaseModel):
    mean_pitch_hz: float
    pitch_range_hz: float
    pitch_contour: str
    tone_classification: Optional[str] = None
    confidence: float


class ToneDetectionResponse(BaseModel):
    success: bool
    recognized_text: Optional[str] = None
    tone_analysis: Optional[ToneAnalysis] = None
    expected_tones: Optional[str] = None
    tone_accuracy: Optional[float] = None
    feedback: Optional[str] = None
    error: Optional[str] = None


class PronunciationFeedback(BaseModel):
    success: bool
    overall_score: float
    accuracy: float
    fluency: float
    prosody: float
    detailed_feedback: List[Dict]
    suggestions: List[str]
    audio_url: Optional[str] = None
