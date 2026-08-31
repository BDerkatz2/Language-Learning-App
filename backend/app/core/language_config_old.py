"""Language support configuration and capabilities"""

from typing import Dict, List, Optional
from enum import Enum


class FeatureSupport(Enum):
    FULL = "full"  # Feature fully supported with high accuracy
    PARTIAL = "partial"  # Feature available but with limitations
    EXPERIMENTAL = "experimental"  # Available but accuracy not guaranteed
    UNAVAILABLE = "unavailable"  # Feature not available


class LanguageConfig:
    """Configuration for language-specific features and support levels"""
    
    # Language capabilities
    LANGUAGE_SUPPORT = {
        # Major European Languages
        "en-US": {
            "name": "English (US)",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.FULL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["en-US-JennyNeural", "en-US-GuyNeural", "en-US-AriaNeural"],
            "formality_levels": ["casual", "neutral", "formal"],
            "special_features": ["idioms", "slang", "regional_variants"]
        },
        "es-ES": {
            "name": "Spanish (Spain)",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.FULL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["es-ES-ElviraNeural", "es-ES-AlvaroNeural"],
            "formality_levels": ["tú", "usted"],
            "special_features": ["regional_variants", "latin_american"]
        },
        "fr-FR": {
            "name": "French",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.FULL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["fr-FR-DeniseNeural", "fr-FR-HenriNeural"],
            "formality_levels": ["tu", "vous"],
            "special_features": ["liaison", "regional_accents"]
        },
        "de-DE": {
            "name": "German",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.FULL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["de-DE-KatjaNeural", "de-DE-ConradNeural"],
            "formality_levels": ["du", "Sie"],
            "special_features": ["cases", "compound_words"]
        },
        
        # Asian Languages
        "zh-CN": {
            "name": "Chinese (Mandarin)",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.FULL,
            "tone_detection": FeatureSupport.FULL,  # Full tone support for Mandarin
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["zh-CN-XiaoxiaoNeural", "zh-CN-YunxiNeural"],
            "formality_levels": ["casual", "formal"],
            "special_features": ["tones", "pinyin", "traditional_characters"],
            "tones": [1, 2, 3, 4, 5]  # Four tones + neutral
        },
        "ja-JP": {
            "name": "Japanese",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.FULL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["ja-JP-NanamiNeural", "ja-JP-KeitaNeural"],
            "formality_levels": ["casual", "polite", "honorific"],
            "special_features": ["keigo", "pitch_accent", "kanji_levels"],
            "writing_systems": ["hiragana", "katakana", "kanji"]
        },
        "ko-KR": {
            "name": "Korean",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.FULL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["ko-KR-SunHiNeural", "ko-KR-InJoonNeural"],
            "formality_levels": ["반말", "존댓말"],
            "special_features": ["honorifics", "sino_korean"]
        },
        
        # Other Tonal Languages
        "th-TH": {
            "name": "Thai",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.PARTIAL,
            "tone_detection": FeatureSupport.EXPERIMENTAL,  # Needs custom implementation
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["th-TH-PremwadeeNeural", "th-TH-NiwatNeural"],
            "formality_levels": ["casual", "polite"],
            "special_features": ["tones", "no_spaces"],
            "tones": [1, 2, 3, 4, 5]  # Five tones
        },
        "vi-VN": {
            "name": "Vietnamese",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.PARTIAL,
            "tone_detection": FeatureSupport.EXPERIMENTAL,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["vi-VN-HoaiMyNeural", "vi-VN-NamMinhNeural"],
            "formality_levels": ["casual", "formal"],
            "special_features": ["tones", "diacritics"],
            "tones": [1, 2, 3, 4, 5, 6]  # Six tones
        },
        
        # Additional Languages
        "ar-SA": {
            "name": "Arabic",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.PARTIAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["ar-SA-ZariyahNeural", "ar-SA-HamedNeural"],
            "formality_levels": ["casual", "formal", "classical"],
            "special_features": ["rtl", "dialects", "diglossia"],
            "direction": "rtl"
        },
        "ru-RU": {
            "name": "Russian",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.FULL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["ru-RU-SvetlanaNeural", "ru-RU-DmitryNeural"],
            "formality_levels": ["ты", "вы"],
            "special_features": ["cases", "aspect", "stress_patterns"]
        },
        "pt-BR": {
            "name": "Portuguese (Brazil)",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.FULL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["pt-BR-FranciscaNeural", "pt-BR-AntonioNeural"],
            "formality_levels": ["você", "senhor/senhora"],
            "special_features": ["regional_variants"]
        },
        "it-IT": {
            "name": "Italian",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.FULL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["it-IT-ElsaNeural", "it-IT-DiegoNeural"],
            "formality_levels": ["tu", "Lei"],
            "special_features": ["regional_dialects"]
        },
        "hi-IN": {
            "name": "Hindi",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.PARTIAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["hi-IN-SwaraNeural", "hi-IN-MadhurNeural"],
            "formality_levels": ["casual", "formal"],
            "special_features": ["devanagari", "honorifics"]
        }
    }
    
    @classmethod
    def get_language_config(cls, language_code: str) -> Optional[Dict]:
        """Get configuration for a specific language"""
        return cls.LANGUAGE_SUPPORT.get(language_code)
    
    @classmethod
    def is_feature_available(
        cls, 
        language_code: str, 
        feature: str
    ) -> FeatureSupport:
        """Check if a feature is available for a language"""
        config = cls.get_language_config(language_code)
        if not config:
            return FeatureSupport.UNAVAILABLE
        
        return config.get(feature, FeatureSupport.UNAVAILABLE)
    
    @classmethod
    def get_supported_languages(
        cls, 
        feature: Optional[str] = None,
        min_support: FeatureSupport = FeatureSupport.PARTIAL
    ) -> List[Dict]:
        """Get list of supported languages, optionally filtered by feature"""
        languages = []
        
        for code, config in cls.LANGUAGE_SUPPORT.items():
            if feature:
                support = config.get(feature, FeatureSupport.UNAVAILABLE)
                if support.value >= min_support.value:
                    languages.append({
                        "code": code,
                        "name": config["name"],
                        "support_level": support.value
                    })
            else:
                languages.append({
                    "code": code,
                    "name": config["name"]
                })
        
        return languages
    
    @classmethod
    def get_formality_levels(cls, language_code: str) -> List[str]:
        """Get available formality levels for a language"""
        config = cls.get_language_config(language_code)
        if not config:
            return ["neutral"]
        return config.get("formality_levels", ["neutral"])
    
    @classmethod
    def supports_tones(cls, language_code: str) -> bool:
        """Check if language is tonal"""
        config = cls.get_language_config(language_code)
        if not config:
            return False
        return config.get("tone_detection") != FeatureSupport.UNAVAILABLE
    
    @classmethod
    def get_available_voices(cls, language_code: str) -> List[str]:
        """Get available TTS voices for a language"""
        config = cls.get_language_config(language_code)
        if not config:
            return []
        return config.get("tts_voices", [])
    
    @classmethod
    def validate_language_request(
        cls,
        language_code: str,
        requested_features: List[str]
    ) -> Dict:
        """Validate if requested features are available for a language"""
        config = cls.get_language_config(language_code)
        
        if not config:
            return {
                "valid": False,
                "error": f"Language '{language_code}' is not supported",
                "supported_languages": cls.get_supported_languages()
            }
        
        unavailable_features = []
        warnings = []
        
        for feature in requested_features:
            support = config.get(feature, FeatureSupport.UNAVAILABLE)
            
            if support == FeatureSupport.UNAVAILABLE:
                unavailable_features.append(feature)
            elif support == FeatureSupport.EXPERIMENTAL:
                warnings.append(f"{feature} is experimental for {config['name']}")
            elif support == FeatureSupport.PARTIAL:
                warnings.append(f"{feature} has limited support for {config['name']}")
        
        return {
            "valid": len(unavailable_features) == 0,
            "language": config["name"],
            "unavailable_features": unavailable_features,
            "warnings": warnings
        }
