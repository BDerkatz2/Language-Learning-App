"""Speech service - combines Azure Speech and Claude for comprehensive analysis"""

from typing import Optional, Dict, List
import logging

from app.services.azure_speech_service import AzureSpeechService
from app.services.claude_service import ClaudeService
from app.services.tone_detection_service import ToneDetectionService
from app.models.user import SpeechAnalysis
from app.core.language_config import LanguageConfig, FeatureSupport
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)


class SpeechService:
    def __init__(self, db: Optional[AsyncSession] = None):
        self.db = db
        self.azure_speech = AzureSpeechService()
        self.claude_service = ClaudeService()
        self.tone_detector = ToneDetectionService()
        self.language_config = LanguageConfig

    async def recognize_speech(
        self, 
        audio_data: bytes, 
        language: str = "en-US"
    ) -> Optional[str]:
        """Recognize speech from audio"""
        try:
            result = await self.azure_speech.recognize_speech(audio_data, language)
            if result.get("success"):
                return result.get("text")
            return None
        except Exception as e:
            logger.error(f"Error recognizing speech: {str(e)}")
            return None

    async def synthesize_speech(
        self, 
        text: str, 
        language: str = "en-US",
        voice_name: Optional[str] = None
    ) -> bytes:
        """Synthesize speech from text"""
        try:
            audio_data = await self.azure_speech.synthesize_speech(
                text=text,
                language=language,
                voice_name=voice_name
            )
            return audio_data
        except Exception as e:
            logger.error(f"Error synthesizing speech: {str(e)}")
            raise

    async def analyze_pronunciation(
        self, 
        audio_data: bytes, 
        reference_text: str,
        language: str = "en-US",
        user_id: Optional[str] = None
    ) -> dict:
        """Analyze pronunciation quality with detailed feedback"""
        try:
            # Check if pronunciation assessment is available for this language
            support = self.language_config.is_feature_available(
                language, 
                "pronunciation_assessment"
            )
            
            if support == FeatureSupport.UNAVAILABLE:
                return {
                    "success": False,
                    "error": f"Pronunciation assessment is not available for {language}",
                    "alternative": "Speech recognition is available, but detailed pronunciation scoring is not supported."
                }
            
            if support == FeatureSupport.EXPERIMENTAL:
                logger.warning(f"Pronunciation assessment for {language} is experimental")
            # Get pronunciation assessment from Azure
            pronunciation_result = await self.azure_speech.assess_pronunciation(
                audio_data=audio_data,
                reference_text=reference_text,
                language=language
            )
            
            if not pronunciation_result.get("success"):
                return {
                    "success": False,
                    "error": pronunciation_result.get("error", "Pronunciation assessment failed")
                }
            
            # Get detailed feedback from Claude
            feedback_prompt = f"""
            Analyze this pronunciation assessment and provide helpful feedback:
            
            Reference text: {reference_text}
            Recognized text: {pronunciation_result.get('recognized_text', '')}
            
            Scores:
            - Accuracy: {pronunciation_result.get('accuracy_score', 0)}/100
            - Pronunciation: {pronunciation_result.get('pronunciation_score', 0)}/100
            - Fluency: {pronunciation_result.get('fluency_score', 0)}/100
            - Completeness: {pronunciation_result.get('completeness_score', 0)}/100
            
            Word-level details:
            {pronunciation_result.get('words', [])}
            
            Provide:
            1. Overall assessment
            2. Specific areas for improvement
            3. Tips for better pronunciation
            4. Encouragement and next steps
            """
            
            claude_feedback = await self.claude_service.generate_response(
                prompt=feedback_prompt,
                system_prompt="You are a helpful language learning assistant specializing in pronunciation feedback."
            )
            
            result = {
                "success": True,
                "recognized_text": pronunciation_result.get("recognized_text"),
                "accuracy_score": pronunciation_result.get("accuracy_score"),
                "pronunciation_score": pronunciation_result.get("pronunciation_score"),
                "fluency_score": pronunciation_result.get("fluency_score"),
                "completeness_score": pronunciation_result.get("completeness_score"),
                "words": pronunciation_result.get("words", []),
                "feedback": claude_feedback,
            }
            
            # Save to database if user_id provided
            if user_id and self.db:
                speech_analysis = SpeechAnalysis(
                    user_id=user_id,
                    language=language,
                    recognized_text=pronunciation_result.get("recognized_text"),
                    expected_text=reference_text,
                    accuracy_score=pronunciation_result.get("accuracy_score"),
                    pronunciation_score=pronunciation_result.get("pronunciation_score"),
                    fluency_score=pronunciation_result.get("fluency_score"),
                    feedback={"claude_feedback": claude_feedback}
                )
                self.db.add(speech_analysis)
                await self.db.commit()
            
            return result
            
        except Exception as e:
            logger.error(f"Error analyzing pronunciation: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

    async def detect_tone(
        self,
        audio_data: bytes,
        language: str,
        reference_text: str,
        expected_tones: Optional[List[str]] = None
    ) -> Dict:
        """
        Detect and analyze tones for tonal languages and pitch accent languages
        Now uses specialized ToneDetectionService
        """
        try:
            # Use the advanced tone detection service
            result = await self.tone_detector.detect_and_analyze_tone(
                audio_data=audio_data,
                language_code=language,
                reference_text=reference_text,
                expected_tones=expected_tones
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Error detecting tone: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def get_tone_system_info(self, language: str) -> Dict:
        """Get detailed information about a language's tone system"""
        return self.tone_detector.get_tone_system_summary(language) or {
            "error": f"Tone system information not available for {language}"
        }
    
    async def compare_with_native(
        self,
        learner_audio: bytes,
        native_audio: bytes,
        language: str,
        reference_text: str
    ) -> Dict:
        """Compare learner's tone production with native speaker"""
        return await self.tone_detector.compare_tone_production(
            learner_audio=learner_audio,
            native_audio=native_audio,
            language_code=language,
            reference_text=reference_text
        )
