"""Advanced tone detection service for tonal and pitch accent languages"""

from typing import Dict, List, Optional, Tuple
import logging

from app.core.language_config import (
    LanguageConfig, 
    ToneSystemType, 
    ToneScope, 
    FeatureSupport
)
from app.services.azure_speech_service import AzureSpeechService
from app.services.claude_service import ClaudeService

logger = logging.getLogger(__name__)


class ToneDetectionService:
    """
    Specialized service for detecting and analyzing tones, pitch accents,
    and prosodic features across different language families
    """
    
    def __init__(self):
        self.azure_speech = AzureSpeechService()
        self.claude_service = ClaudeService()
        self.language_config = LanguageConfig
    
    async def detect_and_analyze_tone(
        self,
        audio_data: bytes,
        language_code: str,
        reference_text: str,
        expected_tones: Optional[List[str]] = None
    ) -> Dict:
        """
        Main entry point for tone detection - routes to appropriate analyzer
        based on language's tonal system type
        """
        # Validate language support
        is_valid, message = self.language_config.validate_language_request(
            language_code,
            "tone_detection",
            min_support_level=FeatureSupport.EXPERIMENTAL
        )
        
        if not is_valid:
            return {
                "success": False,
                "error": message,
                "tone_system": "unavailable"
            }
        
        # Get tone system configuration
        tone_system = self.language_config.get_tone_system(language_code)
        if not tone_system:
            return {
                "success": False,
                "error": "Tone system configuration not found"
            }
        
        # Route to appropriate analyzer
        if tone_system.type == ToneSystemType.LEXICAL:
            return await self._analyze_lexical_tones(
                audio_data, language_code, reference_text, expected_tones, tone_system
            )
        elif tone_system.type == ToneSystemType.PITCH_ACCENT:
            return await self._analyze_pitch_accent(
                audio_data, language_code, reference_text, tone_system
            )
        elif tone_system.type == ToneSystemType.GRAMMATICAL:
            return await self._analyze_grammatical_tones(
                audio_data, language_code, reference_text, tone_system
            )
        else:
            return {
                "success": False,
                "error": f"Tone system type {tone_system.type} not implemented"
            }
    
    async def _analyze_lexical_tones(
        self,
        audio_data: bytes,
        language_code: str,
        reference_text: str,
        expected_tones: Optional[List[str]],
        tone_system
    ) -> Dict:
        """
        Analyze lexical tones (Mandarin, Cantonese, Vietnamese, Thai, etc.)
        Handles both register tones and contour tones
        """
        try:
            # Use Azure Speech for initial recognition
            recognition_result = await self.azure_speech.recognize_speech(
                audio_data,
                language_code
            )
            
            if not recognition_result.get("success"):
                return {
                    "success": False,
                    "error": "Speech recognition failed",
                    "details": recognition_result
                }
            
            # Prepare context for Claude analysis
            tone_context = {
                "language": language_code,
                "tone_type": "lexical",
                "scope": tone_system.scope.value,
                "number_of_tones": tone_system.number_of_tones,
                "tone_patterns": tone_system.tone_patterns,
                "has_contours": tone_system.contour_tones,
                "has_registers": tone_system.register_tones,
                "has_sandhi": tone_system.has_tone_sandhi,
                "sandhi_complexity": tone_system.sandhi_complexity,
                "phonation": tone_system.phonation_contrast,
                "reference_text": reference_text,
                "expected_tones": expected_tones or []
            }
            
            # Use Claude for detailed tone analysis
            analysis_prompt = self._build_lexical_tone_prompt(
                recognition_result.get("text", ""),
                tone_context
            )
            
            claude_analysis = await self.claude_service.generate_response(
                prompt=analysis_prompt,
                system_prompt="You are an expert phonetician specializing in tonal language analysis."
            )
            
            return {
                "success": True,
                "tone_system_type": "lexical",
                "scope": tone_system.scope.value,
                "recognized_text": recognition_result.get("text", ""),
                "reference_text": reference_text,
                "tone_analysis": claude_analysis,
                "number_of_tones": tone_system.number_of_tones,
                "tone_patterns": tone_system.tone_patterns,
                "has_tone_sandhi": tone_system.has_tone_sandhi,
                "phonation_contrast": tone_system.phonation_contrast,
                "azure_confidence": recognition_result.get("confidence", 0),
                "notes": tone_system.notes
            }
            
        except Exception as e:
            logger.error(f"Error analyzing lexical tones: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _analyze_pitch_accent(
        self,
        audio_data: bytes,
        language_code: str,
        reference_text: str,
        tone_system
    ) -> Dict:
        """
        Analyze pitch accent patterns (Swedish, Norwegian, Serbo-Croatian, Lithuanian, Japanese)
        Focus on word-level or syllable-level pitch patterns
        """
        try:
            recognition_result = await self.azure_speech.recognize_speech(
                audio_data,
                language_code
            )
            
            if not recognition_result.get("success"):
                return {
                    "success": False,
                    "error": "Speech recognition failed"
                }
            
            pitch_context = {
                "language": language_code,
                "tone_type": "pitch_accent",
                "scope": tone_system.scope.value,
                "accent_patterns": tone_system.tone_patterns,
                "number_of_accents": tone_system.number_of_tones,
                "has_contours": tone_system.contour_tones,
                "reference_text": reference_text
            }
            
            analysis_prompt = self._build_pitch_accent_prompt(
                recognition_result.get("text", ""),
                pitch_context
            )
            
            claude_analysis = await self.claude_service.generate_response(
                prompt=analysis_prompt,
                system_prompt="You are an expert in prosodic phonology and pitch accent systems."
            )
            
            return {
                "success": True,
                "tone_system_type": "pitch_accent",
                "scope": tone_system.scope.value,
                "recognized_text": recognition_result.get("text", ""),
                "reference_text": reference_text,
                "pitch_accent_analysis": claude_analysis,
                "accent_patterns": tone_system.tone_patterns,
                "notes": tone_system.notes,
                "azure_confidence": recognition_result.get("confidence", 0)
            }
            
        except Exception as e:
            logger.error(f"Error analyzing pitch accent: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _analyze_grammatical_tones(
        self,
        audio_data: bytes,
        language_code: str,
        reference_text: str,
        tone_system
    ) -> Dict:
        """
        Analyze grammatical tones (less common, but exists in some African languages)
        Tone marks grammatical function rather than lexical meaning
        """
        try:
            recognition_result = await self.azure_speech.recognize_speech(
                audio_data,
                language_code
            )
            
            if not recognition_result.get("success"):
                return {
                    "success": False,
                    "error": "Speech recognition failed"
                }
            
            gram_context = {
                "language": language_code,
                "tone_type": "grammatical",
                "scope": tone_system.scope.value,
                "reference_text": reference_text
            }
            
            analysis_prompt = self._build_grammatical_tone_prompt(
                recognition_result.get("text", ""),
                gram_context
            )
            
            claude_analysis = await self.claude_service.generate_response(
                prompt=analysis_prompt,
                system_prompt="You are an expert in African linguistics and grammatical tone systems."
            )
            
            return {
                "success": True,
                "tone_system_type": "grammatical",
                "scope": tone_system.scope.value,
                "recognized_text": recognition_result.get("text", ""),
                "reference_text": reference_text,
                "grammatical_tone_analysis": claude_analysis,
                "notes": tone_system.notes
            }
            
        except Exception as e:
            logger.error(f"Error analyzing grammatical tones: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _build_lexical_tone_prompt(self, recognized_text: str, context: Dict) -> str:
        """Build prompt for lexical tone analysis"""
        return f"""Analyze the tonal accuracy of this speech sample in {context['language']}.

**Tone System Information:**
- Type: Lexical tones (distinguish word meaning)
- Scope: {context['scope']}-level tones
- Number of tones: {context['number_of_tones']}
- Tone patterns: {', '.join(context['tone_patterns'])}
- Contour tones: {context['has_contours']}
- Register tones: {context['has_registers']}
- Tone sandhi: {context['has_sandhi']} (complexity: {context['sandhi_complexity']})
- Phonation contrast: {context['phonation']}

**Speech Sample:**
- Recognized: "{recognized_text}"
- Reference: "{context['reference_text']}"
- Expected tones: {context['expected_tones'] if context['expected_tones'] else 'Not specified'}

**Please analyze:**
1. Accuracy of each tone on each syllable
2. Common tone errors (e.g., confusing rising with high-rising)
3. Tone sandhi application (if applicable)
4. Phonation quality (breathy/creaky if applicable)
5. Overall tone accuracy score (0-100)
6. Specific feedback for improvement

Provide detailed, constructive feedback suitable for language learners."""
    
    def _build_pitch_accent_prompt(self, recognized_text: str, context: Dict) -> str:
        """Build prompt for pitch accent analysis"""
        return f"""Analyze the pitch accent patterns in this speech sample in {context['language']}.

**Pitch Accent System:**
- Type: Pitch accent (word-level prosody)
- Scope: {context['scope']}-level
- Number of accent types: {context['number_of_accents']}
- Accent patterns: {', '.join(context['accent_patterns'])}
- Has contours: {context['has_contours']}

**Speech Sample:**
- Recognized: "{recognized_text}"
- Reference: "{context['reference_text']}"

**Please analyze:**
1. Placement of pitch accent on each word
2. Accuracy of accent type (rising/falling patterns)
3. Common pitch accent errors
4. Word-level prosody assessment
5. Overall accent accuracy score (0-100)
6. Tips for improving pitch accent production

Provide clear feedback appropriate for intermediate language learners."""
    
    def _build_grammatical_tone_prompt(self, recognized_text: str, context: Dict) -> str:
        """Build prompt for grammatical tone analysis"""
        return f"""Analyze the grammatical tone usage in this speech sample in {context['language']}.

**Grammatical Tone System:**
- Type: Grammatical tones (mark grammatical function)
- Scope: {context['scope']}-level

**Speech Sample:**
- Recognized: "{recognized_text}"
- Reference: "{context['reference_text']}"

**Please analyze:**
1. Correctness of grammatical tone markers
2. Tone pattern accuracy for tense/aspect/mood
3. Common grammatical tone errors
4. Overall grammatical tone accuracy (0-100)
5. Feedback for improvement

Provide detailed linguistic feedback."""
    
    async def compare_tone_production(
        self,
        learner_audio: bytes,
        native_audio: bytes,
        language_code: str,
        reference_text: str
    ) -> Dict:
        """
        Compare learner's tone production with native speaker
        Useful for languages with complex tone sandhi
        """
        learner_result = await self.detect_and_analyze_tone(
            learner_audio,
            language_code,
            reference_text
        )
        
        native_result = await self.detect_and_analyze_tone(
            native_audio,
            language_code,
            reference_text
        )
        
        return {
            "learner_analysis": learner_result,
            "native_analysis": native_result,
            "comparison": await self._generate_comparison(learner_result, native_result)
        }
    
    async def _generate_comparison(
        self,
        learner_result: Dict,
        native_result: Dict
    ) -> str:
        """Generate comparison between learner and native production"""
        prompt = f"""Compare these two tone productions and provide specific feedback:

**Native Speaker:**
{native_result.get('tone_analysis', 'N/A')}

**Learner:**
{learner_result.get('tone_analysis', 'N/A')}

Provide:
1. Key differences in tone production
2. Specific areas where learner needs improvement
3. Positive aspects of learner's production
4. Practice recommendations"""
        
        return await self.claude_service.generate_response(
            prompt=prompt,
            system_prompt="You are a language pedagogy expert specializing in tone teaching."
        )
    
    @staticmethod
    def get_languages_by_tone_scope(scope: ToneScope) -> List[str]:
        """Get all languages with a specific tone scope"""
        return [
            code for code, config in LanguageConfig.LANGUAGE_SUPPORT.items()
            if config["tone_system"].scope == scope
        ]
    
    @staticmethod
    def get_languages_with_tone_sandhi() -> List[str]:
        """Get all languages that have tone sandhi rules"""
        return [
            code for code, config in LanguageConfig.LANGUAGE_SUPPORT.items()
            if config["tone_system"].has_tone_sandhi
        ]
    
    @staticmethod
    def get_tone_system_summary(language_code: str) -> Optional[Dict]:
        """Get human-readable summary of language's tone system"""
        tone_system = LanguageConfig.get_tone_system(language_code)
        config = LanguageConfig.get_language_config(language_code)
        
        if not tone_system or not config:
            return None
        
        return {
            "language": config["name"],
            "type": tone_system.type.value,
            "description": tone_system.notes,
            "complexity": {
                "number_of_tones": tone_system.number_of_tones,
                "scope": tone_system.scope.value,
                "has_contours": tone_system.contour_tones,
                "has_registers": tone_system.register_tones,
                "tone_sandhi": tone_system.sandhi_complexity,
                "phonation": tone_system.phonation_contrast,
                "downdrift": tone_system.downdrift
            },
            "patterns": tone_system.tone_patterns,
            "learning_difficulty": tone_system.sandhi_complexity if tone_system.has_tone_sandhi else "none"
        }
