"""Database models for native speaker audio library"""
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, JSON, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.core.database import Base


class AudioQuality(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    STUDIO = "studio"


class SpeakerGender(str, enum.Enum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"


class SpeakerAge(str, enum.Enum):
    CHILD = "child"
    YOUNG = "young"
    ADULT = "adult"
    SENIOR = "senior"


class RecordingSource(str, enum.Enum):
    AZURE_TTS = "azure_tts"
    USER_UPLOAD = "user_upload"
    IMPORTED = "imported"


class NativeSpeaker(Base):
    __tablename__ = "native_speakers"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    language = Column(String, nullable=False, index=True)
    dialect = Column(String, nullable=False)
    gender = Column(SQLEnum(SpeakerGender, values_callable=lambda obj: [e.value for e in obj]), nullable=False)
    age = Column(SQLEnum(SpeakerAge, values_callable=lambda obj: [e.value for e in obj]), nullable=False)
    region = Column(String, nullable=True)
    avatar_url = Column(String, nullable=True)
    bio = Column(String, nullable=False)
    recording_count = Column(Integer, default=0)
    rating = Column(Float, default=0.0)
    is_verified = Column(Boolean, default=False)
    is_azure_voice = Column(Boolean, default=False)  # True if Azure TTS voice
    azure_voice_name = Column(String, nullable=True)  # e.g., "zh-CN-XiaoxiaoNeural"
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    recordings = relationship("AudioRecording", back_populates="speaker")


class AudioRecording(Base):
    __tablename__ = "audio_recordings"

    id = Column(String, primary_key=True, index=True)
    speaker_id = Column(String, ForeignKey("native_speakers.id"), nullable=False)
    text = Column(String, nullable=False)
    translation = Column(String, nullable=True)
    language = Column(String, nullable=False, index=True)
    tone = Column(String, nullable=True, index=True)
    tags = Column(JSON, default=list)  # List of tags
    audio_url = Column(String, nullable=True)  # URL or path to audio file
    quality = Column(SQLEnum(AudioQuality, values_callable=lambda obj: [e.value for e in obj]), nullable=False)
    duration_ms = Column(Integer, nullable=False)
    sample_rate = Column(Integer, default=44100)
    format = Column(String, default="mp3")
    recorded_at = Column(DateTime, default=datetime.utcnow)
    download_count = Column(Integer, default=0)
    rating = Column(Float, default=0.0)
    is_premium = Column(Boolean, default=False)
    source = Column(SQLEnum(RecordingSource, values_callable=lambda obj: [e.value for e in obj]), default=RecordingSource.AZURE_TTS)
    extra_metadata = Column(JSON, nullable=True)  # Additional metadata (renamed from metadata)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # For user uploads
    uploaded_by = Column(String, nullable=True)  # User ID who uploaded
    is_approved = Column(Boolean, default=False)  # For moderation
    moderation_notes = Column(String, nullable=True)

    # Relationships
    speaker = relationship("NativeSpeaker", back_populates="recordings")
    collection_entries = relationship("CollectionRecording", back_populates="recording")


class AudioCollection(Base):
    __tablename__ = "audio_collections"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(String, nullable=False)
    language = Column(String, nullable=False, index=True)
    category = Column(String, nullable=False, index=True)
    cover_image_url = Column(String, nullable=True)
    recording_count = Column(Integer, default=0)
    is_featured = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    recordings = relationship("CollectionRecording", back_populates="collection")


class CollectionRecording(Base):
    """Junction table for many-to-many relationship between collections and recordings"""
    __tablename__ = "collection_recordings"

    collection_id = Column(String, ForeignKey("audio_collections.id"), primary_key=True)
    recording_id = Column(String, ForeignKey("audio_recordings.id"), primary_key=True)
    order = Column(Integer, default=0)  # Order within collection

    # Relationships
    collection = relationship("AudioCollection", back_populates="recordings")
    recording = relationship("AudioRecording", back_populates="collection_entries")
