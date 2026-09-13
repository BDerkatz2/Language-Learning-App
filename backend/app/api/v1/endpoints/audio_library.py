"""API endpoints for native speaker audio library"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from app.core.database import get_db, get_redis
from app.core.config import settings
from app.core.admin_auth import get_current_admin_user
from app.core.cache import CacheService
from app.services.audio_library_service import AudioLibraryService
from app.schemas.audio_library import (
    NativeSpeakerResponse, NativeSpeakerCreate,
    AudioRecordingResponse, AudioRecordingCreate, AudioRecordingUpload, AudioRecordingWithSpeaker,
    AudioCollectionResponse, AudioCollectionCreate,
    AudioLibraryFilter, AzureGenerateRequest,
    SpeakersListResponse, RecordingsListResponse, CollectionsListResponse
)

router = APIRouter()


async def get_audio_service(db: AsyncSession = Depends(get_db)) -> AudioLibraryService:
    """Dependency to get audio library service"""
    redis_client = get_redis()
    cache_service = CacheService(redis_client) if redis_client else None

    return AudioLibraryService(
        db=db,
        azure_speech_key=settings.AZURE_SPEECH_KEY,
        azure_region=settings.AZURE_REGION,
        audio_storage_path=settings.AUDIO_STORAGE_PATH,
        cache_service=cache_service
    )


# Azure TTS Generation
@router.post("/generate", response_model=AudioRecordingResponse)
async def generate_audio_with_azure(
    request: AzureGenerateRequest,
    service: AudioLibraryService = Depends(get_audio_service)
):
    """Generate audio using Azure TTS"""
    try:
        recording = await service.generate_audio_with_azure(request)
        return recording
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Speakers
@router.get("/speakers", response_model=SpeakersListResponse)
async def get_speakers(
    language: Optional[str] = None,
    limit: int = 20,
    offset: int = 0,
    service: AudioLibraryService = Depends(get_audio_service)
):
    """Get list of native speakers"""
    speakers, total = await service.get_speakers(language=language, limit=limit, offset=offset)
    return {"speakers": speakers, "total": total}


@router.get("/speakers/{speaker_id}", response_model=NativeSpeakerResponse)
async def get_speaker(
    speaker_id: str,
    service: AudioLibraryService = Depends(get_audio_service)
):
    """Get speaker by ID"""
    speaker = await service.get_speaker(speaker_id)
    if not speaker:
        raise HTTPException(status_code=404, detail="Speaker not found")
    return speaker


@router.post("/speakers", response_model=NativeSpeakerResponse)
async def create_speaker(
    speaker_data: NativeSpeakerCreate,
    service: AudioLibraryService = Depends(get_audio_service)
):
    """Create a new speaker (for non-Azure voices)"""
    speaker = await service.create_speaker(speaker_data)
    return speaker


@router.get("/speakers/{speaker_id}/recordings", response_model=RecordingsListResponse)
async def get_speaker_recordings(
    speaker_id: str,
    limit: int = 50,
    service: AudioLibraryService = Depends(get_audio_service)
):
    """Get all recordings by a speaker"""
    filters = AudioLibraryFilter(limit=limit)
    recordings, total = await service.search_recordings(filters)
    # Filter by speaker_id
    recordings = [r for r in recordings if r.speaker_id == speaker_id]
    return {"recordings": recordings, "total": len(recordings)}


# Recordings
@router.get("/recordings", response_model=RecordingsListResponse)
async def search_recordings(
    language: Optional[str] = None,
    tone: Optional[str] = None,
    tags: Optional[str] = None,  # Comma-separated
    gender: Optional[str] = None,
    age: Optional[str] = None,
    min_quality: Optional[str] = None,
    premium_only: Optional[bool] = None,
    search: Optional[str] = None,
    source: Optional[str] = None,
    approved_only: bool = True,
    limit: int = 20,
    offset: int = 0,
    service: AudioLibraryService = Depends(get_audio_service)
):
    """Search recordings with filters"""
    # Parse tags
    tag_list = tags.split(",") if tags else None

    filters = AudioLibraryFilter(
        language=language,
        tone=tone,
        tags=tag_list,
        gender=gender,
        age=age,
        min_quality=min_quality,
        premium_only=premium_only,
        search=search,
        source=source,
        approved_only=approved_only,
        limit=limit,
        offset=offset
    )

    recordings, total = await service.search_recordings(filters)
    return {"recordings": recordings, "total": total}


@router.get("/recordings/{recording_id}", response_model=AudioRecordingResponse)
async def get_recording(
    recording_id: str,
    service: AudioLibraryService = Depends(get_audio_service)
):
    """Get recording by ID"""
    recording = await service.get_recording(recording_id)
    if not recording:
        raise HTTPException(status_code=404, detail="Recording not found")
    return recording


@router.post("/recordings", response_model=AudioRecordingResponse)
async def create_recording_from_azure(
    recording_data: AudioRecordingCreate,
    service: AudioLibraryService = Depends(get_audio_service)
):
    """Create a recording using Azure TTS"""
    request = AzureGenerateRequest(
        text=recording_data.text,
        language=recording_data.language,
        translation=recording_data.translation,
        tone=recording_data.tone,
        tags=recording_data.tags,
        quality=recording_data.quality
    )

    recording = await service.generate_audio_with_azure(request, speaker_id=recording_data.speaker_id)
    return recording


@router.post("/recordings/upload", response_model=AudioRecordingResponse)
async def upload_recording(
    text: str = Form(...),
    language: str = Form(...),
    translation: Optional[str] = Form(None),
    tone: Optional[str] = Form(None),
    tags: Optional[str] = Form(None),  # Comma-separated
    quality: str = Form("medium"),
    speaker_id: Optional[str] = Form(None),
    uploaded_by: str = Form(...),  # User ID
    audio_file: UploadFile = File(...),
    service: AudioLibraryService = Depends(get_audio_service)
):
    """Upload a user-recorded audio file (requires moderation)"""
    tag_list = tags.split(",") if tags else []

    recording_data = AudioRecordingUpload(
        text=text,
        language=language,
        translation=translation,
        tone=tone,
        tags=tag_list,
        quality=quality,
        speaker_id=speaker_id
    )

    recording = await service.create_user_recording(
        recording_data=recording_data,
        audio_file=audio_file.file,
        uploaded_by=uploaded_by
    )

    return recording


@router.patch("/recordings/{recording_id}/approve", response_model=AudioRecordingResponse,
              dependencies=[Depends(get_current_admin_user)])
async def approve_recording(
    recording_id: str,
    approved: bool,
    notes: Optional[str] = None,
    service: AudioLibraryService = Depends(get_audio_service)
):
    """Approve or reject a user-uploaded recording (admin only)"""
    recording = await service.approve_recording(recording_id, approved, notes)
    return recording


# Collections
@router.get("/collections", response_model=CollectionsListResponse)
async def get_collections(
    language: Optional[str] = None,
    featured: bool = False,
    service: AudioLibraryService = Depends(get_audio_service)
):
    """Get audio collections"""
    collections = await service.get_collections(language=language, featured=featured)

    # Add recording_ids to response
    result = []
    for col in collections:
        recordings = await service.get_collection_recordings(col.id)
        col_dict = {
            **col.__dict__,
            "recording_ids": [r.id for r in recordings]
        }
        result.append(col_dict)

    return {"collections": result, "total": len(result)}


@router.get("/collections/{collection_id}/recordings", response_model=RecordingsListResponse)
async def get_collection_recordings(
    collection_id: str,
    service: AudioLibraryService = Depends(get_audio_service)
):
    """Get all recordings in a collection"""
    recordings = await service.get_collection_recordings(collection_id)
    return {"recordings": recordings, "total": len(recordings)}


@router.post("/collections", response_model=AudioCollectionResponse)
async def create_collection(
    collection_data: AudioCollectionCreate,
    service: AudioLibraryService = Depends(get_audio_service)
):
    """Create a new audio collection"""
    collection = await service.create_collection(collection_data)

    collection_dict = {
        **collection.__dict__,
        "recording_ids": collection_data.recording_ids
    }

    return collection_dict
