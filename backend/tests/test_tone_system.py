"""
Test script to verify tonal language configuration and tone detection service

Run this to validate the implementation:
python -m pytest backend/tests/test_tone_system.py -v
"""

import pytest
from app.core.language_config import (
    LanguageConfig,
    ToneSystemType,
    ToneScope,
    FeatureSupport
)
from app.services.tone_detection_service import ToneDetectionService


class TestLanguageConfiguration:
    """Test language configuration system"""
    
    def test_mandarin_configuration(self):
        """Test Mandarin Chinese configuration"""
        config = LanguageConfig.get_language_config("zh-CN")
        
        assert config is not None
        assert config["name"] == "Chinese (Mandarin)"
        assert config["tone_detection"] == FeatureSupport.FULL
        assert config["tone_system"].type == ToneSystemType.LEXICAL
        assert config["tone_system"].number_of_tones == 5
        assert config["tone_system"].has_tone_sandhi is True
        assert config["tone_system"].sandhi_complexity == "complex"
    
    def test_vietnamese_configuration(self):
        """Test Vietnamese configuration"""
        config = LanguageConfig.get_language_config("vi-VN")
        
        assert config["tone_system"].number_of_tones == 6
        assert config["tone_system"].phonation_contrast is True
        assert config["tone_detection"] == FeatureSupport.EXPERIMENTAL
    
    def test_swedish_pitch_accent(self):
        """Test Swedish pitch accent configuration"""
        config = LanguageConfig.get_language_config("sv-SE")
        
        assert config["tone_system"].type == ToneSystemType.PITCH_ACCENT
        assert config["tone_system"].scope == ToneScope.WORD
        assert config["tone_system"].number_of_tones == 2
    
    def test_yoruba_downdrift(self):
        """Test Yoruba downdrift configuration"""
        config = LanguageConfig.get_language_config("yo-NG")
        
        assert config["tone_system"].downdrift is True
        assert config["tone_system"].register_tones is True
        assert len(config["tone_system"].tone_patterns) == 3  # H, M, L
    
    def test_luganda_mora_scope(self):
        """Test Luganda mora-based tones"""
        config = LanguageConfig.get_language_config("lg-UG")
        
        assert config["tone_system"].scope == ToneScope.MORA
        assert config["tone_system"].number_of_tones == 2
    
    def test_feature_validation(self):
        """Test feature validation"""
        # Test valid request
        is_valid, message = LanguageConfig.validate_language_request(
            "zh-CN",
            "tone_detection",
            FeatureSupport.FULL
        )
        assert is_valid is True
        
        # Test experimental language
        is_valid, message = LanguageConfig.validate_language_request(
            "hmn",
            "tone_detection",
            FeatureSupport.EXPERIMENTAL
        )
        assert is_valid is True
        assert "experimental" in message.lower()
        
        # Test unavailable feature
        is_valid, message = LanguageConfig.validate_language_request(
            "en-US",
            "tone_detection",
            FeatureSupport.FULL
        )
        assert is_valid is False
    
    def test_tone_support_check(self):
        """Test tone support checking"""
        # Tonal languages
        assert LanguageConfig.supports_tones("zh-CN") is True
        assert LanguageConfig.supports_tones("yo-NG") is True
        assert LanguageConfig.supports_tones("sv-SE") is True  # Pitch accent
        
        # Non-tonal languages
        assert LanguageConfig.supports_tones("en-US") is False
        assert LanguageConfig.supports_tones("qu-PE") is False
    
    def test_tone_sandhi_check(self):
        """Test tone sandhi detection"""
        assert LanguageConfig.has_tone_sandhi("zh-CN") is True
        assert LanguageConfig.has_tone_sandhi("my-MM") is True
        assert LanguageConfig.has_tone_sandhi("vi-VN") is False
        assert LanguageConfig.has_tone_sandhi("th-TH") is False
    
    def test_get_languages_by_type(self):
        """Test filtering languages by tone type"""
        lexical_langs = LanguageConfig.get_languages_by_tone_type(ToneSystemType.LEXICAL)
        pitch_accent_langs = LanguageConfig.get_languages_by_tone_type(ToneSystemType.PITCH_ACCENT)
        
        assert "zh-CN" in lexical_langs
        assert "vi-VN" in lexical_langs
        assert "sv-SE" in pitch_accent_langs
        assert "sr-RS" in pitch_accent_langs
    
    def test_all_languages_have_tone_system(self):
        """Ensure all languages have tone system configuration"""
        for code, config in LanguageConfig.LANGUAGE_SUPPORT.items():
            assert "tone_system" in config
            assert config["tone_system"].type in ToneSystemType
            assert config["tone_system"].scope in ToneScope
            assert isinstance(config["tone_system"].number_of_tones, int)
            assert isinstance(config["tone_system"].tone_patterns, list)


class TestToneDetectionService:
    """Test tone detection service"""
    
    def test_service_initialization(self):
        """Test service can be initialized"""
        service = ToneDetectionService()
        assert service is not None
        assert service.azure_speech is not None
        assert service.claude_service is not None
    
    def test_get_languages_by_scope(self):
        """Test getting languages by tone scope"""
        syllable_langs = ToneDetectionService.get_languages_by_tone_scope(ToneScope.SYLLABLE)
        mora_langs = ToneDetectionService.get_languages_by_tone_scope(ToneScope.MORA)
        word_langs = ToneDetectionService.get_languages_by_tone_scope(ToneScope.WORD)
        
        assert "zh-CN" in syllable_langs
        assert "lg-UG" in mora_langs
        assert "sv-SE" in word_langs
    
    def test_get_languages_with_sandhi(self):
        """Test getting languages with tone sandhi"""
        sandhi_langs = ToneDetectionService.get_languages_with_tone_sandhi()
        
        assert "zh-CN" in sandhi_langs
        assert "ig-NG" in sandhi_langs
        assert "vi-VN" not in sandhi_langs
    
    def test_tone_system_summary(self):
        """Test getting tone system summary"""
        summary = ToneDetectionService.get_tone_system_summary("zh-CN")
        
        assert summary is not None
        assert summary["language"] == "Chinese (Mandarin)"
        assert summary["type"] == "lexical"
        assert summary["complexity"]["number_of_tones"] == 5
        assert summary["complexity"]["tone_sandhi"] == "complex"
        assert len(summary["patterns"]) == 5


class TestLinguisticAccuracy:
    """Test linguistic accuracy of configurations"""
    
    def test_mandarin_tone_patterns(self):
        """Test Mandarin tone patterns are correct"""
        config = LanguageConfig.get_language_config("zh-CN")
        patterns = config["tone_system"].tone_patterns
        
        # Should have: high-level, rising, dipping, falling, neutral
        assert len(patterns) == 5
        assert any("55" in p or "high-level" in p for p in patterns)
        assert any("35" in p or "rising" in p for p in patterns)
        assert any("214" in p or "dipping" in p for p in patterns)
        assert any("51" in p or "falling" in p for p in patterns)
        assert any("neutral" in p for p in patterns)
    
    def test_cantonese_tone_count(self):
        """Test Cantonese has 6 tones (modern analysis)"""
        config = LanguageConfig.get_language_config("zh-HK")
        assert config["tone_system"].number_of_tones == 6
    
    def test_yoruba_three_level_tones(self):
        """Test Yoruba has 3 level tones"""
        config = LanguageConfig.get_language_config("yo-NG")
        patterns = config["tone_system"].tone_patterns
        
        assert config["tone_system"].number_of_tones == 3
        assert config["tone_system"].contour_tones is False
        assert config["tone_system"].register_tones is True
    
    def test_hmong_eight_tones(self):
        """Test Hmong (White) has 8 tones"""
        config = LanguageConfig.get_language_config("hmn")
        assert config["tone_system"].number_of_tones == 8
        assert config["tone_system"].phonation_contrast is True
    
    def test_swedish_two_accents(self):
        """Test Swedish has 2 pitch accents"""
        config = LanguageConfig.get_language_config("sv-SE")
        assert config["tone_system"].number_of_tones == 2
        assert "accent 1" in str(config["tone_system"].tone_patterns).lower()
        assert "accent 2" in str(config["tone_system"].tone_patterns).lower()


class TestEdgeCases:
    """Test edge cases and error handling"""
    
    def test_invalid_language_code(self):
        """Test handling of invalid language code"""
        config = LanguageConfig.get_language_config("invalid-code")
        assert config is None
    
    def test_non_tonal_language_tone_detection(self):
        """Test that non-tonal languages correctly report no tone support"""
        assert LanguageConfig.supports_tones("en-US") is False
        assert LanguageConfig.supports_tones("qu-PE") is False
        
        is_valid, _ = LanguageConfig.validate_language_request(
            "en-US",
            "tone_detection"
        )
        assert is_valid is False
    
    def test_all_languages_have_valid_support_levels(self):
        """Ensure all support levels are valid enums"""
        for code, config in LanguageConfig.LANGUAGE_SUPPORT.items():
            assert config["speech_recognition"] in FeatureSupport
            assert config["pronunciation_assessment"] in FeatureSupport
            assert config["tone_detection"] in FeatureSupport
            assert config["text_analysis"] in FeatureSupport
            assert config["content_generation"] in FeatureSupport


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
