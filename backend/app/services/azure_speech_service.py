import azure.cognitiveservices.speech as speechsdk
from typing import Optional, List
import logging
import librosa
import numpy as np

from app.core.config import settings

logger = logging.getLogger(__name__)


class AzureSpeechService:
    """Service for Azure Speech Recognition and Analysis"""
    
    def __init__(self):
        self.speech_config = speechsdk.SpeechConfig(
            subscription=settings.AZURE_SPEECH_KEY,
            region=settings.AZURE_SPEECH_REGION
        )
    
    async def recognize_speech(
        self,
        audio_data: bytes,
        language: str = "en-US"
    ) -> dict:
        """
        Convert speech to text using Azure Speech Services
        """
        try:
            # Configure speech recognition
            self.speech_config.speech_recognition_language = language
            
            # Create audio config from bytes
            audio_stream = speechsdk.audio.PushAudioInputStream()
            audio_stream.write(audio_data)
            audio_stream.close()
            
            audio_config = speechsdk.audio.AudioConfig(stream=audio_stream)
            
            # Create speech recognizer
            speech_recognizer = speechsdk.SpeechRecognizer(
                speech_config=self.speech_config,
                audio_config=audio_config
            )
            
            # Recognize speech
            result = speech_recognizer.recognize_once()
            
            if result.reason == speechsdk.ResultReason.RecognizedSpeech:
                return {
                    "success": True,
                    "text": result.text,
                    "confidence": result.properties.get(
                        speechsdk.PropertyId.SpeechServiceResponse_JsonResult
                    )
                }
            elif result.reason == speechsdk.ResultReason.NoMatch:
                return {
                    "success": False,
                    "error": "No speech recognized"
                }
            else:
                return {
                    "success": False,
                    "error": f"Recognition failed: {result.reason}"
                }
                
        except Exception as e:
            logger.error(f"Error in speech recognition: {str(e)}")
            raise
    
    async def assess_pronunciation(
        self,
        audio_data: bytes,
        reference_text: str,
        language: str = "en-US"
    ) -> dict:
        """
        Assess pronunciation accuracy using Azure Pronunciation Assessment
        """
        try:
            # Configure pronunciation assessment
            pronunciation_config = speechsdk.PronunciationAssessmentConfig(
                reference_text=reference_text,
                grading_system=speechsdk.PronunciationAssessmentGradingSystem.HundredMark,
                granularity=speechsdk.PronunciationAssessmentGranularity.Phoneme,
                enable_miscue=True
            )
            
            self.speech_config.speech_recognition_language = language
            
            # Create audio config
            audio_stream = speechsdk.audio.PushAudioInputStream()
            audio_stream.write(audio_data)
            audio_stream.close()
            
            audio_config = speechsdk.audio.AudioConfig(stream=audio_stream)
            
            # Create recognizer with pronunciation assessment
            speech_recognizer = speechsdk.SpeechRecognizer(
                speech_config=self.speech_config,
                audio_config=audio_config
            )
            
            pronunciation_config.apply_to(speech_recognizer)
            
            # Recognize and assess
            result = speech_recognizer.recognize_once()
            
            if result.reason == speechsdk.ResultReason.RecognizedSpeech:
                pronunciation_result = speechsdk.PronunciationAssessmentResult(result)
                
                return {
                    "success": True,
                    "recognized_text": result.text,
                    "accuracy_score": pronunciation_result.accuracy_score,
                    "pronunciation_score": pronunciation_result.pronunciation_score,
                    "completeness_score": pronunciation_result.completeness_score,
                    "fluency_score": pronunciation_result.fluency_score,
                    "word_level_details": self._extract_word_details(result)
                }
            else:
                return {
                    "success": False,
                    "error": "Pronunciation assessment failed"
                }
                
        except Exception as e:
            logger.error(f"Error in pronunciation assessment: {str(e)}")
            raise
    
    def _extract_word_details(self, result) -> List[dict]:
        """Extract word-level pronunciation details"""
        try:
            import json
            
            json_result = result.properties.get(
                speechsdk.PropertyId.SpeechServiceResponse_JsonResult
            )
            
            if json_result:
                data = json.loads(json_result)
                words = data.get('NBest', [{}])[0].get('Words', [])
                
                return [
                    {
                        "word": word.get('Word'),
                        "accuracy_score": word.get('PronunciationAssessment', {}).get('AccuracyScore'),
                        "error_type": word.get('PronunciationAssessment', {}).get('ErrorType')
                    }
                    for word in words
                ]
            
            return []
            
        except Exception as e:
            logger.error(f"Error extracting word details: {str(e)}")
            return []
    
    async def analyze_tone(
        self,
        audio_data: bytes,
        language: str = "zh-CN"
    ) -> dict:
        """
        Analyze tone patterns in tonal languages
        Uses pitch analysis for tone detection
        """
        try:
            # Load audio using librosa
            import io
            audio_io = io.BytesIO(audio_data)
            
            # Load audio data
            y, sr = librosa.load(audio_io, sr=None)
            
            # Extract pitch using librosa
            pitches, magnitudes = librosa.piptrack(y=y, sr=sr)
            
            # Get pitch over time
            pitch_values = []
            for t in range(pitches.shape[1]):
                index = magnitudes[:, t].argmax()
                pitch = pitches[index, t]
                if pitch > 0:  # Valid pitch
                    pitch_values.append(pitch)
            
            if not pitch_values:
                return {
                    "success": False,
                    "error": "Could not extract pitch information"
                }
            
            # Analyze pitch patterns
            pitch_array = np.array(pitch_values)
            mean_pitch = np.mean(pitch_array)
            pitch_range = np.ptp(pitch_array)
            pitch_contour = self._classify_pitch_contour(pitch_array)
            
            return {
                "success": True,
                "mean_pitch_hz": float(mean_pitch),
                "pitch_range_hz": float(pitch_range),
                "pitch_contour": pitch_contour,
                "tone_classification": self._classify_tone(pitch_contour, language),
                "confidence": 0.85  # Placeholder - would need ML model for actual confidence
            }
            
        except Exception as e:
            logger.error(f"Error in tone analysis: {str(e)}")
            raise
    
    def _classify_pitch_contour(self, pitches: np.ndarray) -> str:
        """Classify pitch contour pattern"""
        if len(pitches) < 2:
            return "flat"
        
        # Calculate pitch changes
        diff = np.diff(pitches)
        rising = np.sum(diff > 0)
        falling = np.sum(diff < 0)
        
        total = len(diff)
        rising_ratio = rising / total
        falling_ratio = falling / total
        
        if rising_ratio > 0.7:
            return "rising"
        elif falling_ratio > 0.7:
            return "falling"
        elif rising_ratio > 0.4 and falling_ratio > 0.4:
            return "dipping"
        else:
            return "flat"
    
    def _classify_tone(self, contour: str, language: str) -> Optional[str]:
        """
        Map contour to language-specific tone
        This is simplified - production would use ML models
        """
        tone_mappings = {
            "zh-CN": {  # Mandarin
                "flat": "First tone (flat)",
                "rising": "Second tone (rising)",
                "dipping": "Third tone (dipping)",
                "falling": "Fourth tone (falling)"
            },
            "vi-VN": {  # Vietnamese
                "flat": "Ngang (level)",
                "rising": "Sắc (rising sharp)",
                "falling": "Huyền (falling)",
                "dipping": "Hỏi (dipping-rising)"
            },
            "th-TH": {  # Thai
                "flat": "Mid tone",
                "rising": "Rising tone",
                "falling": "Falling tone",
                "dipping": "Low tone"
            }
        }
        
        return tone_mappings.get(language, {}).get(contour, "Unknown")
