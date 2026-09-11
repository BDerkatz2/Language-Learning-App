"""Service for Azure TTS integration and audio library management"""
import os
import uuid
import azure.cognitiveservices.speech as speechsdk
from typing import Optional, List, BinaryIO
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_, and_
from sqlalchemy.orm import selectinload
from app.models.audio_library import (
    NativeSpeaker, AudioRecording, AudioCollection, CollectionRecording,
    AudioQuality, SpeakerGender, SpeakerAge, RecordingSource
)
from app.schemas.audio_library import (
    NativeSpeakerCreate, AudioRecordingCreate, AudioRecordingUpload,
    AudioCollectionCreate, AudioLibraryFilter, AzureGenerateRequest
)
from app.core.cache import CacheService, CacheKeys, CacheTTL


# Azure Voice Mapping (predefined native speakers)
AZURE_VOICES = {
    "mandarin": [
        {
            "id": "azure_xiaoxiao",
            "name": "Xiaoxiao",
            "voice_name": "zh-CN-XiaoxiaoNeural",
            "gender": SpeakerGender.FEMALE,
            "age": SpeakerAge.YOUNG,
            "dialect": "Standard Mandarin",
            "region": "Beijing",
            "bio": "Young female voice from Beijing, perfect for standard Mandarin pronunciation"
        },
        {
            "id": "azure_yunxi",
            "name": "Yunxi",
            "voice_name": "zh-CN-YunxiNeural",
            "gender": SpeakerGender.MALE,
            "age": SpeakerAge.YOUNG,
            "dialect": "Standard Mandarin",
            "region": "Beijing",
            "bio": "Young male voice from Beijing, clear and natural"
        },
    ],
    "vietnamese": [
        {
            "id": "azure_hoanmai",
            "name": "HoaiMy",
            "voice_name": "vi-VN-HoaiMyNeural",
            "gender": SpeakerGender.FEMALE,
            "age": SpeakerAge.ADULT,
            "dialect": "Northern Vietnamese",
            "region": "Hanoi",
            "bio": "Female voice from Hanoi, authentic Northern Vietnamese accent"
        },
    ],
    "thai": [
        {
            "id": "azure_premwadee",
            "name": "Premwadee",
            "voice_name": "th-TH-PremwadeeNeural",
            "gender": SpeakerGender.FEMALE,
            "age": SpeakerAge.ADULT,
            "dialect": "Central Thai",
            "region": "Bangkok",
            "bio": "Female voice from Bangkok, standard Thai pronunciation"
        },
    ],
    "cantonese": [
        {
            "id": "azure_hiugaai",
            "name": "HiuGaai",
            "voice_name": "zh-HK-HiuGaaiNeural",
            "gender": SpeakerGender.FEMALE,
            "age": SpeakerAge.YOUNG,
            "dialect": "Hong Kong Cantonese",
            "region": "Hong Kong",
            "bio": "Young female voice from Hong Kong, authentic Cantonese tones"
        },
    ],
    "japanese": [
        {
            "id": "azure_nanami",
            "name": "Nanami",
            "voice_name": "ja-JP-NanamiNeural",
            "gender": SpeakerGender.FEMALE,
            "age": SpeakerAge.YOUNG,
            "dialect": "Tokyo Standard",
            "region": "Tokyo",
            "bio": "Young female voice from Tokyo, natural pitch accent patterns"
        },
        {
            "id": "azure_keita",
            "name": "Keita",
            "voice_name": "ja-JP-KeitaNeural",
            "gender": SpeakerGender.MALE,
            "age": SpeakerAge.YOUNG,
            "dialect": "Tokyo Standard",
            "region": "Tokyo",
            "bio": "Young male voice from Tokyo, clear pitch accent pronunciation"
        },
    ],
    "korean": [
        {
            "id": "azure_sunhi",
            "name": "SunHi",
            "voice_name": "ko-KR-SunHiNeural",
            "gender": SpeakerGender.FEMALE,
            "age": SpeakerAge.YOUNG,
            "dialect": "Seoul Standard",
            "region": "Seoul",
            "bio": "Young female voice from Seoul, natural Korean intonation"
        },
        {
            "id": "azure_injoon",
            "name": "InJoon",
            "voice_name": "ko-KR-InJoonNeural",
            "gender": SpeakerGender.MALE,
            "age": SpeakerAge.ADULT,
            "dialect": "Seoul Standard",
            "region": "Seoul",
            "bio": "Adult male voice from Seoul, professional Korean pronunciation"
        },
    ],
    "swahili": [
        {
            "id": "azure_zuri",
            "name": "Zuri",
            "voice_name": "sw-KE-ZuriNeural",
            "gender": SpeakerGender.FEMALE,
            "age": SpeakerAge.ADULT,
            "dialect": "Kenyan Swahili",
            "region": "Nairobi",
            "bio": "Female voice from Nairobi, authentic Kenyan Swahili accent"
        },
        {
            "id": "azure_rafiki",
            "name": "Rafiki",
            "voice_name": "sw-KE-RafikiNeural",
            "gender": SpeakerGender.MALE,
            "age": SpeakerAge.ADULT,
            "dialect": "Kenyan Swahili",
            "region": "Nairobi",
            "bio": "Male voice from Nairobi, clear Swahili pronunciation"
        },
    ],
    "tamil": [
        {
            "id": "azure_pallavi",
            "name": "Pallavi",
            "voice_name": "ta-IN-PallaviNeural",
            "gender": SpeakerGender.FEMALE,
            "age": SpeakerAge.ADULT,
            "dialect": "Standard Tamil",
            "region": "Chennai",
            "bio": "Female voice from Chennai, clear Tamil pronunciation with natural intonation"
        },
        {
            "id": "azure_valluvar",
            "name": "Valluvar",
            "voice_name": "ta-IN-ValluvarNeural",
            "gender": SpeakerGender.MALE,
            "age": SpeakerAge.ADULT,
            "dialect": "Standard Tamil",
            "region": "Chennai",
            "bio": "Male voice from Chennai, professional Tamil pronunciation"
        },
    ],
    "telugu": [
        {
            "id": "azure_shruti",
            "name": "Shruti",
            "voice_name": "te-IN-ShrutiNeural",
            "gender": SpeakerGender.FEMALE,
            "age": SpeakerAge.ADULT,
            "dialect": "Standard Telugu",
            "region": "Hyderabad",
            "bio": "Female voice from Hyderabad, natural Telugu pronunciation"
        },
        {
            "id": "azure_mohan",
            "name": "Mohan",
            "voice_name": "te-IN-MohanNeural",
            "gender": SpeakerGender.MALE,
            "age": SpeakerAge.ADULT,
            "dialect": "Standard Telugu",
            "region": "Hyderabad",
            "bio": "Male voice from Hyderabad, clear Telugu pronunciation"
        },
    ]
}


class AudioLibraryService:
    def __init__(self, db: AsyncSession, azure_speech_key: str, azure_region: str, audio_storage_path: str, cache_service: Optional[CacheService] = None):
        self.db = db
        self.azure_speech_key = azure_speech_key
        self.azure_region = azure_region
        self.audio_storage_path = audio_storage_path
        self.cache = cache_service

        # Ensure storage directory exists
        os.makedirs(audio_storage_path, exist_ok=True)

    # Azure TTS Methods
    async def generate_audio_with_azure(
        self,
        request: AzureGenerateRequest,
        speaker_id: Optional[str] = None
    ) -> AudioRecording:
        """Generate audio using Azure TTS and create recording entry"""

        # Get or create speaker
        if speaker_id:
            result = await self.db.execute(
                select(NativeSpeaker).where(NativeSpeaker.id == speaker_id)
            )
            speaker = result.scalar_one_or_none()
            if not speaker or not speaker.is_azure_voice:
                raise ValueError("Invalid Azure speaker ID")
            voice_name = speaker.azure_voice_name
        else:
            # Auto-select voice for language
            voice_name = request.voice_name or self._get_default_voice(request.language)
            speaker = await self._get_or_create_azure_speaker(request.language, voice_name)

        # Configure Azure Speech
        speech_config = speechsdk.SpeechConfig(
            subscription=self.azure_speech_key,
            region=self.azure_region
        )
        speech_config.speech_synthesis_voice_name = voice_name

        # Set quality
        if request.quality == AudioQuality.STUDIO:
            speech_config.set_speech_synthesis_output_format(
                speechsdk.SpeechSynthesisOutputFormat.Audio48Khz192KBitRateMonoMp3
            )
        elif request.quality == AudioQuality.HIGH:
            speech_config.set_speech_synthesis_output_format(
                speechsdk.SpeechSynthesisOutputFormat.Audio24Khz160KBitRateMonoMp3
            )
        else:
            speech_config.set_speech_synthesis_output_format(
                speechsdk.SpeechSynthesisOutputFormat.Audio16Khz128KBitRateMonoMp3
            )

        # Generate audio file
        recording_id = str(uuid.uuid4())
        audio_file_path = os.path.join(self.audio_storage_path, f"{recording_id}.mp3")

        audio_config = speechsdk.audio.AudioOutputConfig(filename=audio_file_path)
        synthesizer = speechsdk.SpeechSynthesizer(
            speech_config=speech_config,
            audio_config=audio_config
        )

        result = synthesizer.speak_text(request.text)

        if result.reason != speechsdk.ResultReason.SynthesizingAudioCompleted:
            raise Exception(f"Azure TTS failed: {result.reason}")

        # Get audio duration (approximate from byte size)
        audio_size = os.path.getsize(audio_file_path)
        bitrate = 128000  # 128 kbps
        duration_ms = int((audio_size * 8 / bitrate) * 1000)

        # Create recording entry
        recording = AudioRecording(
            id=recording_id,
            speaker_id=speaker.id,
            text=request.text,
            translation=request.translation,
            language=request.language,
            tone=request.tone,
            tags=request.tags,
            audio_url=f"/audio/{recording_id}.mp3",
            quality=request.quality,
            duration_ms=duration_ms,
            sample_rate=24000 if request.quality == AudioQuality.HIGH else 16000,
            format="mp3",
            source=RecordingSource.AZURE_TTS,
            is_approved=True  # Azure TTS is pre-approved
        )

        self.db.add(recording)

        # Update speaker recording count
        speaker.recording_count += 1

        await self.db.commit()
        await self.db.refresh(recording)

        return recording

    def _get_default_voice(self, language: str) -> str:
        """Get default Azure voice for language"""
        voices = AZURE_VOICES.get(language, [])
        if not voices:
            raise ValueError(f"No Azure voices available for language: {language}")
        return voices[0]["voice_name"]

    async def _get_or_create_azure_speaker(self, language: str, voice_name: str) -> NativeSpeaker:
        """Get or create Azure TTS speaker"""
        # Find in voice mapping
        voice_info = None
        for lang_voices in AZURE_VOICES.values():
            for voice in lang_voices:
                if voice["voice_name"] == voice_name:
                    voice_info = voice
                    break
            if voice_info:
                break

        if not voice_info:
            raise ValueError(f"Unknown Azure voice: {voice_name}")

        # Check if speaker exists
        result = await self.db.execute(
            select(NativeSpeaker).where(NativeSpeaker.id == voice_info["id"])
        )
        speaker = result.scalar_one_or_none()

        if not speaker:
            speaker = NativeSpeaker(
                id=voice_info["id"],
                name=voice_info["name"],
                language=language,
                dialect=voice_info["dialect"],
                gender=voice_info["gender"],
                age=voice_info["age"],
                region=voice_info.get("region"),
                bio=voice_info["bio"],
                is_azure_voice=True,
                azure_voice_name=voice_name,
                is_verified=True  # Azure voices are verified
            )
            self.db.add(speaker)
            await self.db.commit()
            await self.db.refresh(speaker)

        return speaker

    # Speaker CRUD
    async def create_speaker(self, speaker_data: NativeSpeakerCreate) -> NativeSpeaker:
        """Create a new speaker (for user uploads)"""
        speaker = NativeSpeaker(
            id=str(uuid.uuid4()),
            **speaker_data.model_dump()
        )
        self.db.add(speaker)
        await self.db.commit()
        await self.db.refresh(speaker)
        return speaker

    async def get_speakers(
        self,
        language: Optional[str] = None,
        limit: int = 20,
        offset: int = 0
    ) -> tuple[List[NativeSpeaker], int]:
        """Get list of speakers with optional filtering"""
        # Try cache first
        if self.cache:
            cache_key = f"{CacheKeys.SPEAKERS}:list:{language}:{limit}:{offset}"
            cached = await self.cache.get(cache_key)
            if cached:
                return cached['speakers'], cached['total']

        query = select(NativeSpeaker)

        if language:
            query = query.where(NativeSpeaker.language == language)

        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.db.execute(count_query)
        total = total_result.scalar()

        # Get speakers with pagination
        query = query.offset(offset).limit(limit)
        result = await self.db.execute(query)
        speakers = result.scalars().all()
        speakers_list = list(speakers)

        # Cache result
        if self.cache:
            await self.cache.set(cache_key, {'speakers': speakers_list, 'total': total}, CacheTTL.LONG)

        return speakers_list, total

    async def get_speaker(self, speaker_id: str) -> Optional[NativeSpeaker]:
        """Get speaker by ID"""
        result = await self.db.execute(
            select(NativeSpeaker).where(NativeSpeaker.id == speaker_id)
        )
        return result.scalar_one_or_none()

    # Recording CRUD
    async def create_user_recording(
        self,
        recording_data: AudioRecordingUpload,
        audio_file: BinaryIO,
        uploaded_by: str
    ) -> AudioRecording:
        """Create recording from user upload"""
        recording_id = str(uuid.uuid4())

        # Save audio file
        file_extension = "mp3"  # TODO: Detect from file
        audio_file_path = os.path.join(self.audio_storage_path, f"{recording_id}.{file_extension}")

        with open(audio_file_path, "wb") as f:
            f.write(audio_file.read())

        # Get file size for duration estimation
        audio_size = os.path.getsize(audio_file_path)
        duration_ms = int((audio_size * 8 / 128000) * 1000)  # Rough estimate

        # Get or create speaker
        speaker_id = recording_data.speaker_id
        if not speaker_id:
            # Create anonymous speaker for user upload
            speaker = await self.create_speaker(NativeSpeakerCreate(
                name=f"User Upload {uploaded_by[:8]}",
                language=recording_data.language,
                dialect="Unknown",
                gender=SpeakerGender.OTHER,
                age=SpeakerAge.ADULT,
                bio="User contributed recording",
                is_azure_voice=False
            ))
            speaker_id = speaker.id

        recording = AudioRecording(
            id=recording_id,
            speaker_id=speaker_id,
            **recording_data.model_dump(exclude={"speaker_id"}),
            audio_url=f"/audio/{recording_id}.{file_extension}",
            duration_ms=duration_ms,
            format=file_extension,
            source=RecordingSource.USER_UPLOAD,
            uploaded_by=uploaded_by,
            is_approved=False  # Requires moderation
        )

        self.db.add(recording)
        await self.db.commit()
        await self.db.refresh(recording)

        return recording

    async def search_recordings(
        self,
        filters: AudioLibraryFilter
    ) -> tuple[List[AudioRecording], int]:
        """Search recordings with filters"""
        # Try cache for common queries
        if self.cache and not filters.search:  # Don't cache search queries
            cache_key = f"{CacheKeys.RECORDINGS}:search:{hash(str(filters))}"
            cached = await self.cache.get(cache_key)
            if cached:
                return cached['recordings'], cached['total']

        query = select(AudioRecording).options(selectinload(AudioRecording.speaker))

        # Apply filters
        if filters.language:
            query = query.where(AudioRecording.language == filters.language)

        if filters.tone:
            query = query.where(AudioRecording.tone == filters.tone)

        if filters.tags:
            # Check if any tag matches
            for tag in filters.tags:
                query = query.where(AudioRecording.tags.contains([tag]))

        if filters.gender or filters.age:
            query = query.join(NativeSpeaker)
            if filters.gender:
                query = query.where(NativeSpeaker.gender == filters.gender)
            if filters.age:
                query = query.where(NativeSpeaker.age == filters.age)

        if filters.min_quality:
            quality_order = ["low", "medium", "high", "studio"]
            min_index = quality_order.index(filters.min_quality.value)
            allowed_qualities = quality_order[min_index:]
            query = query.where(AudioRecording.quality.in_(allowed_qualities))

        if filters.premium_only:
            query = query.where(AudioRecording.is_premium == True)

        if filters.source:
            query = query.where(AudioRecording.source == filters.source)

        if filters.approved_only:
            query = query.where(
                or_(
                    AudioRecording.is_approved == True,
                    AudioRecording.source == RecordingSource.AZURE_TTS
                )
            )

        if filters.search:
            search_term = f"%{filters.search}%"
            query = query.where(
                or_(
                    AudioRecording.text.ilike(search_term),
                    AudioRecording.translation.ilike(search_term)
                )
            )

        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.db.execute(count_query)
        total = total_result.scalar()

        # Get recordings with pagination
        query = query.offset(filters.offset).limit(filters.limit)
        result = await self.db.execute(query)
        recordings = result.scalars().all()
        recordings_list = list(recordings)

        # Cache non-search results
        if self.cache and not filters.search:
            cache_key = f"{CacheKeys.RECORDINGS}:search:{hash(str(filters))}"
            await self.cache.set(cache_key, {'recordings': recordings_list, 'total': total}, CacheTTL.MEDIUM)

        return recordings_list, total

    async def get_recording(self, recording_id: str) -> Optional[AudioRecording]:
        """Get recording by ID"""
        result = await self.db.execute(
            select(AudioRecording).where(AudioRecording.id == recording_id)
        )
        return result.scalar_one_or_none()

    async def approve_recording(self, recording_id: str, approved: bool, notes: Optional[str] = None) -> AudioRecording:
        """Approve or reject user-uploaded recording"""
        recording = await self.get_recording(recording_id)
        if not recording:
            raise ValueError("Recording not found")

        recording.is_approved = approved
        recording.moderation_notes = notes

        await self.db.commit()
        await self.db.refresh(recording)

        return recording

    # Collection Methods
    async def create_collection(self, collection_data: AudioCollectionCreate) -> AudioCollection:
        """Create a new collection"""
        collection = AudioCollection(
            id=str(uuid.uuid4()),
            **collection_data.model_dump(exclude={"recording_ids"}),
            recording_count=len(collection_data.recording_ids)
        )
        self.db.add(collection)

        # Add recordings to collection
        for order, recording_id in enumerate(collection_data.recording_ids):
            entry = CollectionRecording(
                collection_id=collection.id,
                recording_id=recording_id,
                order=order
            )
            self.db.add(entry)

        await self.db.commit()
        await self.db.refresh(collection)

        return collection

    async def get_collections(
        self,
        language: Optional[str] = None,
        featured: bool = False
    ) -> List[AudioCollection]:
        """Get collections"""
        query = select(AudioCollection)

        if language:
            query = query.where(AudioCollection.language == language)

        if featured:
            query = query.where(AudioCollection.is_featured == True)

        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_collection_recordings(self, collection_id: str) -> List[AudioRecording]:
        """Get all recordings in a collection"""
        result = await self.db.execute(
            select(CollectionRecording)
            .where(CollectionRecording.collection_id == collection_id)
            .order_by(CollectionRecording.order)
            .options(selectinload(CollectionRecording.recording))
        )
        entries = result.scalars().all()

        return [entry.recording for entry in entries]
