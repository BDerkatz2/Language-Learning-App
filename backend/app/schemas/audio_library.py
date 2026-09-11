"""Pydantic schemas for audio library API"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class AudioQuality(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    STUDIO = "studio"


class SpeakerGender(str, Enum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"


class SpeakerAge(str, Enum):
    CHILD = "child"
    YOUNG = "young"
    ADULT = "adult"
    SENIOR = "senior"


class RecordingSource(str, Enum):
    AZURE_TTS = "azure_tts"
    USER_UPLOAD = "user_upload"
    IMPORTED = "imported"


# Speaker Schemas
class NativeSpeakerBase(BaseModel):
    name: str
    language: str
    dialect: str
    gender: SpeakerGender
    age: SpeakerAge
    region: Optional[str] = None
    avatar_url: Optional[str] = None
    bio: str


class NativeSpeakerCreate(NativeSpeakerBase):
    is_azure_voice: bool = False
    azure_voice_name: Optional[str] = None


class NativeSpeakerResponse(NativeSpeakerBase):
    id: str
    recording_count: int = 0
    rating: float = 0.0
    is_verified: bool = False
    is_azure_voice: bool = False

    class Config:
        from_attributes = True


# Recording Schemas
class AudioRecordingBase(BaseModel):
    text: str
    translation: Optional[str] = None
    language: str
    tone: Optional[str] = None
    tags: List[str] = []
    quality: AudioQuality = AudioQuality.MEDIUM
    is_premium: bool = False


class AudioRecordingCreate(AudioRecordingBase):
    speaker_id: Optional[str] = None  # Auto-selects default Azure voice if not provided


class AudioRecordingUpload(AudioRecordingBase):
    """For user uploads - speaker_id optional"""
    speaker_id: Optional[str] = None


class AudioRecordingResponse(AudioRecordingBase):
    id: str
    speaker_id: str
    audio_url: Optional[str] = None
    duration_ms: int
    sample_rate: int = 44100
    format: str = "mp3"
    recorded_at: datetime
    download_count: int = 0
    rating: float = 0.0
    source: RecordingSource
    metadata: Optional[dict] = None

    class Config:
        from_attributes = True


class AudioRecordingWithSpeaker(AudioRecordingResponse):
    speaker: Optional[NativeSpeakerResponse] = None


# Collection Schemas
class AudioCollectionBase(BaseModel):
    name: str
    description: str
    language: str
    category: str
    cover_image_url: Optional[str] = None
    is_featured: bool = False


class AudioCollectionCreate(AudioCollectionBase):
    recording_ids: List[str] = []


class AudioCollectionResponse(AudioCollectionBase):
    id: str
    recording_count: int = 0
    recording_ids: List[str] = []
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Search/Filter Schemas
class AudioLibraryFilter(BaseModel):
    language: Optional[str] = None
    tone: Optional[str] = None
    tags: Optional[List[str]] = None
    gender: Optional[SpeakerGender] = None
    age: Optional[SpeakerAge] = None
    min_quality: Optional[AudioQuality] = None
    premium_only: Optional[bool] = None
    search: Optional[str] = None
    limit: int = Field(20, ge=1, le=100)
    offset: int = Field(0, ge=0)
    source: Optional[RecordingSource] = None  # Filter by source
    approved_only: bool = True  # Only show approved user uploads


# Response Lists
class SpeakersListResponse(BaseModel):
    speakers: List[NativeSpeakerResponse]
    total: int


class RecordingsListResponse(BaseModel):
    recordings: List[AudioRecordingResponse]
    total: int


class CollectionsListResponse(BaseModel):
    collections: List[AudioCollectionResponse]
    total: int


# Azure TTS Generation Request
class AzureGenerateRequest(BaseModel):
    text: str
    language: str = "mandarin"
    voice_name: Optional[str] = None  # Azure voice name, auto-selected if None
    quality: AudioQuality = AudioQuality.HIGH
    translation: Optional[str] = None
    tone: Optional[str] = None
    tags: List[str] = []
