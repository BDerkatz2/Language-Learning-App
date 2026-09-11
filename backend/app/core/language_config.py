"""Comprehensive language configuration with tonal system support"""

from enum import Enum
from typing import Dict, List, Optional
from dataclasses import dataclass


class FeatureSupport(str, Enum):
    """Level of feature support for a language"""
    FULL = "full"              # Fully supported and tested
    PARTIAL = "partial"        # Works but with limitations
    EXPERIMENTAL = "experimental"  # Available but accuracy not guaranteed
    UNAVAILABLE = "unavailable"    # Not available


class ToneSystemType(str, Enum):
    """Type of tonal system"""
    LEXICAL = "lexical"           # Tone distinguishes word meaning
    GRAMMATICAL = "grammatical"    # Tone marks grammatical function
    PITCH_ACCENT = "pitch_accent"  # Pitch patterns on stressed syllables
    NONE = "none"                  # No tonal system


class ToneScope(str, Enum):
    """Scope of tone application"""
    SYLLABLE = "syllable"  # Tone applies to each syllable
    MORA = "mora"          # Tone applies to mora (sub-syllable unit)
    WORD = "word"          # Tone applies to entire word
    MIXED = "mixed"        # Multiple scopes apply


@dataclass
class ToneSystem:
    """Detailed tonal system configuration"""
    type: ToneSystemType
    scope: ToneScope
    number_of_tones: int
    tone_patterns: List[str]  # e.g., ["high", "rising", "low", "falling"]
    has_tone_sandhi: bool = False  # Tone changes in context
    sandhi_complexity: str = "none"  # none, simple, moderate, complex
    contour_tones: bool = False  # Has rising/falling contours
    register_tones: bool = False  # Has level pitch tones
    downdrift: bool = False  # Progressive lowering of pitch
    has_neutral_tone: bool = False
    phonation_contrast: bool = False  # Breathy, creaky voice
    notes: str = ""


class LanguageConfig:
    """Comprehensive language configuration with detailed tonal system support"""

    LANGUAGE_SUPPORT: Dict[str, dict] = {
        # === TONAL LANGUAGES - ASIA ===

        "zh-CN": {
            "name": "Chinese (Mandarin)",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.FULL,
            "tone_detection": FeatureSupport.FULL,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["zh-CN-XiaoxiaoNeural", "zh-CN-YunxiNeural"],
            "formality_levels": ["casual", "neutral", "formal"],
            "special_features": ["pinyin", "simplified/traditional", "tone_sandhi"],
            "tone_system": ToneSystem(
                type=ToneSystemType.LEXICAL,
                scope=ToneScope.SYLLABLE,
                number_of_tones=5,
                tone_patterns=["high-level (55)", "rising (35)", "low-dipping (214)", "falling (51)", "neutral"],
                has_tone_sandhi=True,
                sandhi_complexity="complex",
                contour_tones=True,
                register_tones=True,
                has_neutral_tone=True,
                notes="Third tone sandhi: becomes rising before another third tone. Extensive tone changes in connected speech."
            )
        },

        "zh-HK": {
            "name": "Chinese (Cantonese)",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.PARTIAL,
            "tone_detection": FeatureSupport.EXPERIMENTAL,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["zh-HK-HiuGaaiNeural", "zh-HK-WanLungNeural"],
            "formality_levels": ["casual", "neutral", "formal"],
            "special_features": ["jyutping", "traditional_characters", "checked_syllables"],
            "tone_system": ToneSystem(
                type=ToneSystemType.LEXICAL,
                scope=ToneScope.SYLLABLE,
                number_of_tones=6,
                tone_patterns=["high-level (55)", "high-rising (25)", "mid-level (33)", "low-falling (21)", "low-rising (23)", "low-level (22)"],
                has_tone_sandhi=False,
                sandhi_complexity="simple",
                contour_tones=True,
                register_tones=True,
                notes="6 distinct tones from traditional 9-tone system. Checked syllables have distinct tone behavior with short vowels."
            )
        },

        "vi-VN": {
            "name": "Vietnamese",
            "speech_recognition": FeatureSupport.PARTIAL,
            "pronunciation_assessment": FeatureSupport.EXPERIMENTAL,
            "tone_detection": FeatureSupport.EXPERIMENTAL,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["vi-VN-HoaiMyNeural"],
            "formality_levels": ["casual", "neutral", "formal"],
            "special_features": ["latin_diacritics", "northern/southern/central_dialects"],
            "tone_system": ToneSystem(
                type=ToneSystemType.LEXICAL,
                scope=ToneScope.SYLLABLE,
                number_of_tones=6,
                tone_patterns=["level (33)", "falling (21)", "rising (35)", "dipping-rising (312)", "high-rising (45)", "heavy (21ˀ)"],
                has_tone_sandhi=False,
                sandhi_complexity="none",
                contour_tones=True,
                register_tones=True,
                phonation_contrast=True,
                notes="Northern: 6 tones. Southern: 5 tones (heavy/dipping merged). Glottalization on heavy tone."
            )
        },

        "th-TH": {
            "name": "Thai",
            "speech_recognition": FeatureSupport.PARTIAL,
            "pronunciation_assessment": FeatureSupport.EXPERIMENTAL,
            "tone_detection": FeatureSupport.EXPERIMENTAL,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["th-TH-PremwadeeNeural"],
            "formality_levels": ["casual", "polite", "formal"],
            "special_features": ["thai_script", "consonant_clusters", "no_word_spaces"],
            "tone_system": ToneSystem(
                type=ToneSystemType.LEXICAL,
                scope=ToneScope.SYLLABLE,
                number_of_tones=5,
                tone_patterns=["mid (33)", "low (21)", "falling (51)", "high (45)", "rising (214)"],
                has_tone_sandhi=False,
                sandhi_complexity="none",
                contour_tones=True,
                register_tones=True,
                notes="Tone determined by consonant class and vowel length. Dead vs. live syllables affect tone realization."
            )
        },

        "lo-LA": {
            "name": "Lao",
            "speech_recognition": FeatureSupport.EXPERIMENTAL,
            "pronunciation_assessment": FeatureSupport.EXPERIMENTAL,
            "tone_detection": FeatureSupport.EXPERIMENTAL,
            "text_analysis": FeatureSupport.PARTIAL,
            "content_generation": FeatureSupport.PARTIAL,
            "tts_voices": [],
            "formality_levels": ["casual", "polite", "formal"],
            "special_features": ["lao_script", "similar_to_thai"],
            "tone_system": ToneSystem(
                type=ToneSystemType.LEXICAL,
                scope=ToneScope.SYLLABLE,
                number_of_tones=6,
                tone_patterns=["mid (33)", "low-falling (21)", "high-falling (53)", "mid-rising (24)", "high (55)", "high-rising (45)"],
                has_tone_sandhi=False,
                sandhi_complexity="none",
                contour_tones=True,
                register_tones=True,
                notes="Similar to Thai tonal system. Tone depends on consonant class and syllable type."
            )
        },

        "my-MM": {
            "name": "Burmese",
            "speech_recognition": FeatureSupport.EXPERIMENTAL,
            "pronunciation_assessment": FeatureSupport.EXPERIMENTAL,
            "tone_detection": FeatureSupport.EXPERIMENTAL,
            "text_analysis": FeatureSupport.PARTIAL,
            "content_generation": FeatureSupport.PARTIAL,
            "tts_voices": ["my-MM-NilarNeural"],
            "formality_levels": ["casual", "polite", "formal"],
            "special_features": ["burmese_script", "extensive_affixes"],
            "tone_system": ToneSystem(
                type=ToneSystemType.LEXICAL,
                scope=ToneScope.SYLLABLE,
                number_of_tones=3,
                tone_patterns=["low (22)", "high (44)", "creaky (33ˀ)"],
                has_tone_sandhi=True,
                sandhi_complexity="moderate",
                contour_tones=False,
                register_tones=True,
                phonation_contrast=True,
                notes="Three primary tones with phonation differences. Creaky tone has glottalization. Reduced tone in unstressed syllables."
            )
        },

        "hmn": {
            "name": "Hmong (White)",
            "speech_recognition": FeatureSupport.EXPERIMENTAL,
            "pronunciation_assessment": FeatureSupport.UNAVAILABLE,
            "tone_detection": FeatureSupport.EXPERIMENTAL,
            "text_analysis": FeatureSupport.EXPERIMENTAL,
            "content_generation": FeatureSupport.EXPERIMENTAL,
            "tts_voices": [],
            "formality_levels": ["neutral"],
            "special_features": ["romanized_rpa", "tone_letters_in_spelling"],
            "tone_system": ToneSystem(
                type=ToneSystemType.LEXICAL,
                scope=ToneScope.SYLLABLE,
                number_of_tones=8,
                tone_patterns=["high (55)", "mid (52)", "high-falling (53)", "mid-rising (24)", "low (22)", "low-rising (21)", "low-glottalized (22ˀ)", "mid-breathy (52ʰ)"],
                has_tone_sandhi=False,
                sandhi_complexity="none",
                contour_tones=True,
                register_tones=True,
                phonation_contrast=True,
                notes="White Hmong dialect. Tones marked with final consonant letters in RPA orthography (b, j, v, m, s, g, d, -)."
            )
        },

        "mni": {
            "name": "Meitei (Manipuri)",
            "speech_recognition": FeatureSupport.EXPERIMENTAL,
            "pronunciation_assessment": FeatureSupport.UNAVAILABLE,
            "tone_detection": FeatureSupport.EXPERIMENTAL,
            "text_analysis": FeatureSupport.EXPERIMENTAL,
            "content_generation": FeatureSupport.EXPERIMENTAL,
            "tts_voices": [],
            "formality_levels": ["neutral"],
            "special_features": ["meitei_mayek_script", "bengali_script"],
            "tone_system": ToneSystem(
                type=ToneSystemType.LEXICAL,
                scope=ToneScope.SYLLABLE,
                number_of_tones=3,
                tone_patterns=["level", "rising", "falling"],
                has_tone_sandhi=False,
                sandhi_complexity="none",
                contour_tones=True,
                register_tones=False,
                notes="Sino-Tibetan language with lexical tone. Limited documentation on precise tone phonetics."
            )
        },

        "hak": {
            "name": "Hakka (Sixian)",
            "speech_recognition": FeatureSupport.EXPERIMENTAL,
            "pronunciation_assessment": FeatureSupport.EXPERIMENTAL,
            "tone_detection": FeatureSupport.EXPERIMENTAL,
            "text_analysis": FeatureSupport.PARTIAL,
            "content_generation": FeatureSupport.PARTIAL,
            "tts_voices": [],
            "formality_levels": ["casual", "neutral", "formal"],
            "special_features": ["traditional/simplified_characters", "romanization_varies"],
            "tone_system": ToneSystem(
                type=ToneSystemType.LEXICAL,
                scope=ToneScope.SYLLABLE,
                number_of_tones=6,
                tone_patterns=["high-level (24/33)", "mid-level (11)", "low-level (31)", "low-falling (53)", "rising (55)", "high-short (5)"],
                has_tone_sandhi=True,
                sandhi_complexity="moderate",
                contour_tones=True,
                register_tones=True,
                notes="Sixian dialect. Entering tone category. Tone sandhi in compounds and reduplications."
            )
        },

        "wuu": {
            "name": "Wu (Shanghainese)",
            "speech_recognition": FeatureSupport.EXPERIMENTAL,
            "pronunciation_assessment": FeatureSupport.EXPERIMENTAL,
            "tone_detection": FeatureSupport.EXPERIMENTAL,
            "text_analysis": FeatureSupport.PARTIAL,
            "content_generation": FeatureSupport.PARTIAL,
            "tts_voices": [],
            "formality_levels": ["casual", "neutral", "formal"],
            "special_features": ["traditional/simplified_characters", "voiced_obstruents", "tone_sandhi_complex"],
            "tone_system": ToneSystem(
                type=ToneSystemType.LEXICAL,
                scope=ToneScope.SYLLABLE,
                number_of_tones=5,
                tone_patterns=["high (52/53)", "mid (34)", "low (23)", "high-short (55)", "low-short (12)"],
                has_tone_sandhi=True,
                sandhi_complexity="very_high",
                contour_tones=True,
                register_tones=True,
                notes="Shanghai dialect (most prominent Wu variety). ~80M speakers. Extensive tone sandhi where entire phrases are resyllabified. Preserves voiced consonants lost in Mandarin."
            )
        },

        "nan": {
            "name": "Min Nan (Hokkien/Taiwanese)",
            "speech_recognition": FeatureSupport.EXPERIMENTAL,
            "pronunciation_assessment": FeatureSupport.EXPERIMENTAL,
            "tone_detection": FeatureSupport.EXPERIMENTAL,
            "text_analysis": FeatureSupport.PARTIAL,
            "content_generation": FeatureSupport.PARTIAL,
            "tts_voices": [],
            "formality_levels": ["casual", "neutral", "formal"],
            "special_features": ["traditional/simplified_characters", "literary_colloquial_readings", "entering_tones"],
            "tone_system": ToneSystem(
                type=ToneSystemType.LEXICAL,
                scope=ToneScope.SYLLABLE,
                number_of_tones=7,
                tone_patterns=["high-level (55)", "high-rising (53)", "low-falling (21)", "mid-stop (32ʔ)", "high-rising-stop (24ʔ)", "low-level (22)", "high-short (5ʔ)"],
                has_tone_sandhi=True,
                sandhi_complexity="high",
                contour_tones=True,
                register_tones=True,
                notes="Southern Min dialect (Taiwanese, Hokkien). ~50M speakers. Complex tone sandhi system. Literary vs. colloquial readings for many characters."
            )
        },

        "hsn": {
            "name": "Xiang (Hunanese)",
            "speech_recognition": FeatureSupport.EXPERIMENTAL,
            "pronunciation_assessment": FeatureSupport.EXPERIMENTAL,
            "tone_detection": FeatureSupport.EXPERIMENTAL,
            "text_analysis": FeatureSupport.PARTIAL,
            "content_generation": FeatureSupport.PARTIAL,
            "tts_voices": [],
            "formality_levels": ["casual", "neutral", "formal"],
            "special_features": ["traditional/simplified_characters", "voiced_initials", "transition_dialect"],
            "tone_system": ToneSystem(
                type=ToneSystemType.LEXICAL,
                scope=ToneScope.SYLLABLE,
                number_of_tones=5,
                tone_patterns=["high-level (33)", "low-rising (13)", "low-falling (21)", "high-falling (55)", "mid-level (22)"],
                has_tone_sandhi=True,
                sandhi_complexity="moderate",
                contour_tones=True,
                register_tones=True,
                notes="Hunan dialect. ~36M speakers. New Xiang varieties losing voiced consonants. Transition zone between Mandarin and southern dialects."
            )
        },

        "gan": {
            "name": "Gan (Jiangxi)",
            "speech_recognition": FeatureSupport.EXPERIMENTAL,
            "pronunciation_assessment": FeatureSupport.EXPERIMENTAL,
            "tone_detection": FeatureSupport.EXPERIMENTAL,
            "text_analysis": FeatureSupport.PARTIAL,
            "content_generation": FeatureSupport.PARTIAL,
            "tts_voices": [],
            "formality_levels": ["casual", "neutral", "formal"],
            "special_features": ["traditional/simplified_characters", "entering_tone_preserved", "nasal_finals"],
            "tone_system": ToneSystem(
                type=ToneSystemType.LEXICAL,
                scope=ToneScope.SYLLABLE,
                number_of_tones=6,
                tone_patterns=["high-level (42)", "low-rising (24)", "rising (214)", "low-falling (21)", "mid-level (33)", "entering (5)"],
                has_tone_sandhi=True,
                sandhi_complexity="moderate",
                contour_tones=True,
                register_tones=True,
                notes="Jiangxi dialect. ~22M speakers. Preserves entering tone (checked syllables with -p, -t, -k endings in Middle Chinese). Complex nasal codas."
            )
        },

        # === TONAL LANGUAGES - AFRICA ===

        "yo-NG": {
            "name": "Yoruba",
            "speech_recognition": FeatureSupport.EXPERIMENTAL,
            "pronunciation_assessment": FeatureSupport.EXPERIMENTAL,
            "tone_detection": FeatureSupport.EXPERIMENTAL,
            "text_analysis": FeatureSupport.PARTIAL,
            "content_generation": FeatureSupport.PARTIAL,
            "tts_voices": [],
            "formality_levels": ["casual", "formal"],
            "special_features": ["latin_diacritics", "nasalized_vowels"],
            "tone_system": ToneSystem(
                type=ToneSystemType.LEXICAL,
                scope=ToneScope.SYLLABLE,
                number_of_tones=3,
                tone_patterns=["high (H)", "mid (M)", "low (L)"],
                has_tone_sandhi=True,
                sandhi_complexity="moderate",
                contour_tones=False,
                register_tones=True,
                downdrift=True,
                notes="Three level tones. Automatic downstep lowers H after L. Tone terracing. Grammatical tone on verbs."
            )
        },

        "ig-NG": {
            "name": "Igbo",
            "speech_recognition": FeatureSupport.EXPERIMENTAL,
            "pronunciation_assessment": FeatureSupport.EXPERIMENTAL,
            "tone_detection": FeatureSupport.EXPERIMENTAL,
            "text_analysis": FeatureSupport.PARTIAL,
            "content_generation": FeatureSupport.PARTIAL,
            "tts_voices": [],
            "formality_levels": ["neutral"],
            "special_features": ["latin_script", "vowel_harmony"],
            "tone_system": ToneSystem(
                type=ToneSystemType.LEXICAL,
                scope=ToneScope.SYLLABLE,
                number_of_tones=2,
                tone_patterns=["high (H)", "low (L)"],
                has_tone_sandhi=True,
                sandhi_complexity="complex",
                contour_tones=False,
                register_tones=True,
                downdrift=True,
                notes="Two-tone system with downstep (!H). Extensive tone spreading and assimilation. Tone terrace effects."
            )
        },

        "ee-GH": {
            "name": "Ewe",
            "speech_recognition": FeatureSupport.EXPERIMENTAL,
            "pronunciation_assessment": FeatureSupport.UNAVAILABLE,
            "tone_detection": FeatureSupport.EXPERIMENTAL,
            "text_analysis": FeatureSupport.EXPERIMENTAL,
            "content_generation": FeatureSupport.EXPERIMENTAL,
            "tts_voices": [],
            "formality_levels": ["neutral"],
            "special_features": ["latin_script", "vowel_harmony"],
            "tone_system": ToneSystem(
                type=ToneSystemType.LEXICAL,
                scope=ToneScope.SYLLABLE,
                number_of_tones=2,
                tone_patterns=["high (H)", "low (L)"],
                has_tone_sandhi=True,
                sandhi_complexity="moderate",
                contour_tones=False,
                register_tones=True,
                downdrift=True,
                notes="Two register tones. Downstep and tone spreading. Grammatical tone on verbs and nouns."
            )
        },

        "lg-UG": {
            "name": "Luganda",
            "speech_recognition": FeatureSupport.EXPERIMENTAL,
            "pronunciation_assessment": FeatureSupport.UNAVAILABLE,
            "tone_detection": FeatureSupport.EXPERIMENTAL,
            "text_analysis": FeatureSupport.EXPERIMENTAL,
            "content_generation": FeatureSupport.EXPERIMENTAL,
            "tts_voices": [],
            "formality_levels": ["neutral"],
            "special_features": ["latin_script", "noun_classes"],
            "tone_system": ToneSystem(
                type=ToneSystemType.LEXICAL,
                scope=ToneScope.MORA,
                number_of_tones=2,
                tone_patterns=["high (H)", "low (L)"],
                has_tone_sandhi=True,
                sandhi_complexity="complex",
                contour_tones=False,
                register_tones=True,
                notes="Mora-based tonal system. Tone can shift position based on grammatical rules (Meeussen's Rule). High tone spreading."
            )
        },

        "zu-ZA": {
            "name": "Zulu",
            "speech_recognition": FeatureSupport.EXPERIMENTAL,
            "pronunciation_assessment": FeatureSupport.EXPERIMENTAL,
            "tone_detection": FeatureSupport.EXPERIMENTAL,
            "text_analysis": FeatureSupport.PARTIAL,
            "content_generation": FeatureSupport.PARTIAL,
            "tts_voices": ["zu-ZA-ThandoNeural"],
            "formality_levels": ["neutral", "formal"],
            "special_features": ["click_consonants", "noun_classes"],
            "tone_system": ToneSystem(
                type=ToneSystemType.LEXICAL,
                scope=ToneScope.SYLLABLE,
                number_of_tones=2,
                tone_patterns=["high (H)", "low (L)"],
                has_tone_sandhi=True,
                sandhi_complexity="complex",
                contour_tones=False,
                register_tones=True,
                downdrift=True,
                notes="Depressor consonants lower following high tones. Complex tone rules with grammatical implications."
            )
        },

        "ha-NG": {
            "name": "Hausa",
            "speech_recognition": FeatureSupport.EXPERIMENTAL,
            "pronunciation_assessment": FeatureSupport.EXPERIMENTAL,
            "tone_detection": FeatureSupport.EXPERIMENTAL,
            "text_analysis": FeatureSupport.PARTIAL,
            "content_generation": FeatureSupport.PARTIAL,
            "tts_voices": [],
            "formality_levels": ["casual", "formal"],
            "special_features": ["arabic_ajami_or_latin_script"],
            "tone_system": ToneSystem(
                type=ToneSystemType.LEXICAL,
                scope=ToneScope.SYLLABLE,
                number_of_tones=3,
                tone_patterns=["high (H)", "low (L)", "falling (HL)"],
                has_tone_sandhi=True,
                sandhi_complexity="moderate",
                contour_tones=True,
                register_tones=True,
                downdrift=True,
                notes="Two level tones plus falling contour. Downstep and tone raising rules. Some grammatical tone."
            )
        },

        "ln-CD": {
            "name": "Lingála",
            "speech_recognition": FeatureSupport.EXPERIMENTAL,
            "pronunciation_assessment": FeatureSupport.UNAVAILABLE,
            "tone_detection": FeatureSupport.EXPERIMENTAL,
            "text_analysis": FeatureSupport.EXPERIMENTAL,
            "content_generation": FeatureSupport.EXPERIMENTAL,
            "tts_voices": [],
            "formality_levels": ["neutral"],
            "special_features": ["latin_script", "bantu_noun_classes"],
            "tone_system": ToneSystem(
                type=ToneSystemType.LEXICAL,
                scope=ToneScope.SYLLABLE,
                number_of_tones=2,
                tone_patterns=["high (H)", "low (L)"],
                has_tone_sandhi=True,
                sandhi_complexity="moderate",
                contour_tones=False,
                register_tones=True,
                downdrift=True,
                notes="Two-tone system with downstep. Tone spreading and plateau effects."
            )
        },

        "bm-ML": {
            "name": "Bambara",
            "speech_recognition": FeatureSupport.EXPERIMENTAL,
            "pronunciation_assessment": FeatureSupport.UNAVAILABLE,
            "tone_detection": FeatureSupport.EXPERIMENTAL,
            "text_analysis": FeatureSupport.EXPERIMENTAL,
            "content_generation": FeatureSupport.EXPERIMENTAL,
            "tts_voices": [],
            "formality_levels": ["neutral"],
            "special_features": ["latin_script", "nko_script_variant"],
            "tone_system": ToneSystem(
                type=ToneSystemType.LEXICAL,
                scope=ToneScope.SYLLABLE,
                number_of_tones=2,
                tone_patterns=["high (H)", "low (L)"],
                has_tone_sandhi=False,
                sandhi_complexity="simple",
                contour_tones=False,
                register_tones=True,
                notes="Simple two-tone system. Minimal tone sandhi. Tone important for lexical distinctions."
            )
        },

        "sw-KE": {
            "name": "Swahili",
            "speech_recognition": FeatureSupport.PARTIAL,
            "pronunciation_assessment": FeatureSupport.EXPERIMENTAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["sw-KE-ZuriNeural", "sw-KE-RafikiNeural"],
            "formality_levels": ["casual", "neutral", "formal"],
            "special_features": ["latin_script", "bantu_noun_classes", "arabic_loanwords"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal language. Uses stress-based prosody. Final-syllable stress common. Penultimate stress in native words."
            )
        },

        "ak-GH": {
            "name": "Akan (Twi)",
            "speech_recognition": FeatureSupport.EXPERIMENTAL,
            "pronunciation_assessment": FeatureSupport.EXPERIMENTAL,
            "tone_detection": FeatureSupport.EXPERIMENTAL,
            "text_analysis": FeatureSupport.PARTIAL,
            "content_generation": FeatureSupport.PARTIAL,
            "tts_voices": [],
            "formality_levels": ["casual", "formal"],
            "special_features": ["latin_script", "tone_letters", "vowel_harmony"],
            "tone_system": ToneSystem(
                type=ToneSystemType.LEXICAL,
                scope=ToneScope.SYLLABLE,
                number_of_tones=3,
                tone_patterns=["high (H)", "mid (M)", "low (L)"],
                has_tone_sandhi=True,
                sandhi_complexity="complex",
                contour_tones=False,
                register_tones=True,
                downdrift=True,
                notes="Three-tone terracing system. Downstep and downdrift. High tone spreading. Tone important for grammar (verb aspects, noun plurals)."
            )
        },

        # === TONAL LANGUAGES - AMERICAS ===

        "nv-US": {
            "name": "Navajo",
            "speech_recognition": FeatureSupport.EXPERIMENTAL,
            "pronunciation_assessment": FeatureSupport.UNAVAILABLE,
            "tone_detection": FeatureSupport.EXPERIMENTAL,
            "text_analysis": FeatureSupport.EXPERIMENTAL,
            "content_generation": FeatureSupport.EXPERIMENTAL,
            "tts_voices": [],
            "formality_levels": ["neutral"],
            "special_features": ["latin_script", "complex_verb_morphology"],
            "tone_system": ToneSystem(
                type=ToneSystemType.LEXICAL,
                scope=ToneScope.SYLLABLE,
                number_of_tones=2,
                tone_patterns=["high (H)", "low (L)"],
                has_tone_sandhi=False,
                sandhi_complexity="none",
                contour_tones=False,
                register_tones=True,
                notes="Two-tone system. Tone interacts with vowel length and nasalization. Important for verb conjugation."
            )
        },

        # === PITCH ACCENT LANGUAGES ===

        "chr-US": {
            "name": "Cherokee",
            "speech_recognition": FeatureSupport.EXPERIMENTAL,
            "pronunciation_assessment": FeatureSupport.UNAVAILABLE,
            "tone_detection": FeatureSupport.EXPERIMENTAL,
            "text_analysis": FeatureSupport.EXPERIMENTAL,
            "content_generation": FeatureSupport.EXPERIMENTAL,
            "tts_voices": [],
            "formality_levels": ["neutral"],
            "special_features": ["cherokee_syllabary", "latin_script"],
            "tone_system": ToneSystem(
                type=ToneSystemType.PITCH_ACCENT,
                scope=ToneScope.SYLLABLE,
                number_of_tones=2,
                tone_patterns=["high-pitched", "low-pitched"],
                has_tone_sandhi=False,
                sandhi_complexity="none",
                contour_tones=False,
                register_tones=True,
                notes="Pitch accent system with limited lexical tone. Tone interacts with vowel length."
            )
        },

        "sr-RS": {
            "name": "Serbo-Croatian",
            "speech_recognition": FeatureSupport.PARTIAL,
            "pronunciation_assessment": FeatureSupport.PARTIAL,
            "tone_detection": FeatureSupport.EXPERIMENTAL,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["sr-RS-SophieNeural"],
            "formality_levels": ["casual", "neutral", "formal"],
            "special_features": ["latin/cyrillic_script", "neo_stokavian"],
            "tone_system": ToneSystem(
                type=ToneSystemType.PITCH_ACCENT,
                scope=ToneScope.WORD,
                number_of_tones=4,
                tone_patterns=["short-rising", "long-rising", "short-falling", "long-falling"],
                has_tone_sandhi=False,
                sandhi_complexity="none",
                contour_tones=True,
                register_tones=False,
                notes="Pitch accent system. Only one accent per word. Accent placement can distinguish words. Post-accented length."
            )
        },

        "nb-NO": {
            "name": "Norwegian (Bokmål)",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.PARTIAL,
            "tone_detection": FeatureSupport.EXPERIMENTAL,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["nb-NO-PernilleNeural"],
            "formality_levels": ["casual", "neutral", "formal"],
            "special_features": ["bokmal/nynorsk_standards"],
            "tone_system": ToneSystem(
                type=ToneSystemType.PITCH_ACCENT,
                scope=ToneScope.WORD,
                number_of_tones=2,
                tone_patterns=["accent 1 (acute)", "accent 2 (grave)"],
                has_tone_sandhi=False,
                sandhi_complexity="none",
                contour_tones=True,
                register_tones=False,
                notes="Pitch accent distinguishes word meaning. Accent 1: single peak. Accent 2: double peak. Applies to stressed syllables."
            )
        },

        "sv-SE": {
            "name": "Swedish",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.PARTIAL,
            "tone_detection": FeatureSupport.EXPERIMENTAL,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["sv-SE-SofieNeural"],
            "formality_levels": ["casual", "neutral", "formal"],
            "special_features": ["dialect_pitch_variation"],
            "tone_system": ToneSystem(
                type=ToneSystemType.PITCH_ACCENT,
                scope=ToneScope.WORD,
                number_of_tones=2,
                tone_patterns=["accent 1 (acute)", "accent 2 (grave)"],
                has_tone_sandhi=False,
                sandhi_complexity="none",
                contour_tones=True,
                register_tones=False,
                notes="Pitch accent system similar to Norwegian. Central Swedish: Accent 1 (HL), Accent 2 (HLH). Varies by dialect."
            )
        },

        "lt-LT": {
            "name": "Lithuanian",
            "speech_recognition": FeatureSupport.PARTIAL,
            "pronunciation_assessment": FeatureSupport.EXPERIMENTAL,
            "tone_detection": FeatureSupport.EXPERIMENTAL,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["lt-LT-OnaNeural"],
            "formality_levels": ["casual", "neutral", "formal"],
            "special_features": ["complex_case_system", "free_stress"],
            "tone_system": ToneSystem(
                type=ToneSystemType.PITCH_ACCENT,
                scope=ToneScope.SYLLABLE,
                number_of_tones=3,
                tone_patterns=["acute (rising)", "circumflex (falling)", "short"],
                has_tone_sandhi=False,
                sandhi_complexity="none",
                contour_tones=True,
                register_tones=False,
                notes="Pitch accent on stressed syllables. Acute: rising pitch. Circumflex: falling pitch. Affects long vowels and diphthongs."
            )
        },

        "ja-JP": {
            "name": "Japanese",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.FULL,
            "tone_detection": FeatureSupport.FULL,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["ja-JP-NanamiNeural", "ja-JP-KeitaNeural"],
            "formality_levels": ["casual", "polite", "formal", "humble", "honorific"],
            "special_features": ["hiragana", "katakana", "kanji", "pitch_patterns", "keigo_system"],
            "tone_system": ToneSystem(
                type=ToneSystemType.PITCH_ACCENT,
                scope=ToneScope.MORA,
                number_of_tones=2,
                tone_patterns=["high (H)", "low (L)"],
                has_tone_sandhi=False,
                sandhi_complexity="none",
                contour_tones=False,
                register_tones=True,
                notes="Mora-based pitch accent. Accent marks the fall from H to L. Multiple accent patterns: atamadaka (head-high), nakadaka (middle-high), odaka (tail-high), heiban (flat). Standard Tokyo dialect."
            )
        },

        "ko-KR": {
            "name": "Korean",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.FULL,
            "tone_detection": FeatureSupport.EXPERIMENTAL,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["ko-KR-SunHiNeural", "ko-KR-InJoonNeural"],
            "formality_levels": ["casual", "polite", "formal", "honorific"],
            "special_features": ["hangul", "sino_korean", "honorifics", "intonation_patterns"],
            "tone_system": ToneSystem(
                type=ToneSystemType.PITCH_ACCENT,
                scope=ToneScope.WORD,
                number_of_tones=2,
                tone_patterns=["high-initial (HH)", "low-initial (HL)"],
                has_tone_sandhi=True,
                sandhi_complexity="moderate",
                contour_tones=True,
                register_tones=True,
                notes="Seoul dialect has pitch patterns. Two-way distinction in phrase-initial position. Intonation crucial for questions vs statements. Middle Korean had full tone system."
            )
        },

        # === NON-TONAL LANGUAGES ===

        "yua-MX": {
            "name": "Yucatec Maya",
            "speech_recognition": FeatureSupport.EXPERIMENTAL,
            "pronunciation_assessment": FeatureSupport.EXPERIMENTAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.PARTIAL,
            "content_generation": FeatureSupport.PARTIAL,
            "tts_voices": ["es-MX-DaliaNeural"],
            "formality_levels": ["neutral", "formal"],
            "special_features": ["latin_script", "glottalized_consonants", "mayan_hieroglyphs", "regional_variants"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal but has glottalized consonants and vowels, which can affect pitch perception."
            )
        },

        "qu-PE": {
            "name": "Quechua",
            "speech_recognition": FeatureSupport.EXPERIMENTAL,
            "pronunciation_assessment": FeatureSupport.EXPERIMENTAL,
            "tone_detection": FeatureSupport.EXPERIMENTAL,
            "text_analysis": FeatureSupport.PARTIAL,
            "content_generation": FeatureSupport.PARTIAL,
            "tts_voices": ["es-PE-CamilaNeural"],
            "formality_levels": ["neutral", "formal"],
            "special_features": ["latin_script", "agglutinative_morphology", "ejective_consonants", "vowel_length"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal. Uses stress and vowel length for prosody."
            )
        },

        "pa-IN": {
            "name": "Punjabi",
            "speech_recognition": FeatureSupport.PARTIAL,
            "pronunciation_assessment": FeatureSupport.EXPERIMENTAL,
            "tone_detection": FeatureSupport.EXPERIMENTAL,
            "text_analysis": FeatureSupport.PARTIAL,
            "content_generation": FeatureSupport.PARTIAL,
            "tts_voices": ["pa-IN-AnanyaNeural"],
            "formality_levels": ["casual", "formal"],
            "special_features": ["gurmukhi_script", "shahmukhi_arabic_script"],
            "tone_system": ToneSystem(
                type=ToneSystemType.LEXICAL,
                scope=ToneScope.SYLLABLE,
                number_of_tones=3,
                tone_patterns=["high (H)", "mid (M)", "low (L)"],
                has_tone_sandhi=False,
                sandhi_complexity="none",
                contour_tones=False,
                register_tones=True,
                notes="Three-tone system developed from lost voiced aspirates. Tone distinguishes minimal pairs."
            )
        },

        "ta-IN": {
            "name": "Tamil",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.PARTIAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["ta-IN-PallaviNeural", "ta-IN-ValluvarNeural"],
            "formality_levels": ["casual", "neutral", "formal"],
            "special_features": ["tamil_script", "retroflex_consonants", "dravidian_grammar"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal language. Stress-based prosody. Initial-syllable stress tendency. Intonation important for questions and emphasis."
            )
        },

        "te-IN": {
            "name": "Telugu",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.PARTIAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["te-IN-ShrutiNeural", "te-IN-MohanNeural"],
            "formality_levels": ["casual", "neutral", "formal"],
            "special_features": ["telugu_script", "retroflex_consonants", "vowel_length_distinction"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal language. Stress typically on first syllable. Dravidian language family. Vowel length and consonant gemination phonemic."
            )
        },

        # Keeping some original non-tonal languages for reference
        "en-US": {
            "name": "English (US)",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.FULL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["en-US-JennyNeural", "en-US-GuyNeural"],
            "formality_levels": ["casual", "neutral", "formal"],
            "special_features": ["idioms", "slang", "regional_variants"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal language with stress-based prosody."
            )
        },

        # European Languages
        "es-ES": {
            "name": "Spanish (Spain)",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.FULL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["es-ES-ElviraNeural", "es-ES-AlvaroNeural"],
            "formality_levels": ["informal_tu", "formal_usted", "very_formal"],
            "special_features": ["gender_agreement", "subjunctive_mood", "regional_variants"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal with syllable-timed rhythm. Stress is phonemic and can change word meaning."
            )
        },

        "fr-FR": {
            "name": "French (France)",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.FULL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["fr-FR-DeniseNeural", "fr-FR-HenriNeural"],
            "formality_levels": ["informal_tu", "formal_vous", "literary"],
            "special_features": ["liaison", "gender_agreement", "nasal_vowels"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal with syllable-timed rhythm. Final syllable stress. Intonation patterns important for questions."
            )
        },

        "de-DE": {
            "name": "German (Germany)",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.FULL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["de-DE-KatjaNeural", "de-DE-ConradNeural"],
            "formality_levels": ["informal_du", "formal_Sie"],
            "special_features": ["compound_words", "grammatical_gender", "case_system"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal with stress-timed rhythm. Word stress typically on first syllable or root. Sentence intonation for emphasis."
            )
        },

        "it-IT": {
            "name": "Italian (Italy)",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.FULL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["it-IT-ElsaNeural", "it-IT-DiegoNeural"],
            "formality_levels": ["informal_tu", "formal_Lei", "plural_Voi"],
            "special_features": ["double_consonants", "gender_agreement", "regional_variants"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal with syllable-timed rhythm. Stress is phonemic. Penultimate syllable stress is most common."
            )
        },

        "pt-PT": {
            "name": "Portuguese (Portugal)",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.FULL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["pt-PT-RaquelNeural", "pt-PT-DuarteNeural"],
            "formality_levels": ["informal_tu", "formal_você", "very_formal_o_senhor"],
            "special_features": ["nasal_vowels", "vowel_reduction", "regional_variants"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal with stress-timed rhythm. Stress is phonemic. Rich vowel system with nasal distinctions."
            )
        },

        "nl-NL": {
            "name": "Dutch (Netherlands)",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.PARTIAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["nl-NL-ColetteNeural", "nl-NL-MaartenNeural"],
            "formality_levels": ["informal_je", "formal_u"],
            "special_features": ["compound_words", "diminutives", "separable_verbs"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal with stress-timed rhythm. Primary stress typically on first syllable. Diphthongs important."
            )
        },

        "pl-PL": {
            "name": "Polish",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.PARTIAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["pl-PL-ZofiaNeural", "pl-PL-MarekNeural"],
            "formality_levels": ["informal_ty", "formal_Pan_Pani"],
            "special_features": ["case_system", "palatalization", "consonant_clusters"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal with stress-timed rhythm. Fixed penultimate syllable stress in most words. Complex consonant system."
            )
        },

        "cs-CZ": {
            "name": "Czech",
            "speech_recognition": FeatureSupport.PARTIAL,
            "pronunciation_assessment": FeatureSupport.PARTIAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.PARTIAL,
            "content_generation": FeatureSupport.PARTIAL,
            "tts_voices": ["cs-CZ-VlastaNeural", "cs-CZ-AntoninNeural"],
            "formality_levels": ["informal_ty", "formal_Vy"],
            "special_features": ["case_system", "vowel_length_distinction", "consonant_clusters"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal with stress-timed rhythm. Fixed first-syllable stress. Vowel length is phonemic."
            )
        },

        "el-GR": {
            "name": "Greek",
            "speech_recognition": FeatureSupport.PARTIAL,
            "pronunciation_assessment": FeatureSupport.PARTIAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.PARTIAL,
            "content_generation": FeatureSupport.PARTIAL,
            "tts_voices": ["el-GR-AthinaNeural", "el-GR-NestorasNeural"],
            "formality_levels": ["informal", "formal"],
            "special_features": ["greek_alphabet", "grammatical_gender", "case_system"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal. Modern Greek has dynamic stress (one per word). Ancient Greek had pitch accent."
            )
        },

        "ro-RO": {
            "name": "Romanian",
            "speech_recognition": FeatureSupport.PARTIAL,
            "pronunciation_assessment": FeatureSupport.PARTIAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.PARTIAL,
            "content_generation": FeatureSupport.PARTIAL,
            "tts_voices": ["ro-RO-AlinaNeural", "ro-RO-EmilNeural"],
            "formality_levels": ["informal_tu", "formal_dumneavoastră"],
            "special_features": ["latin_script", "grammatical_gender", "case_system"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal with syllable-timed rhythm. Stress is variable and can distinguish meanings."
            )
        },

        "hu-HU": {
            "name": "Hungarian",
            "speech_recognition": FeatureSupport.PARTIAL,
            "pronunciation_assessment": FeatureSupport.PARTIAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.PARTIAL,
            "content_generation": FeatureSupport.PARTIAL,
            "tts_voices": ["hu-HU-NoemiNeural", "hu-HU-TamasNeural"],
            "formality_levels": ["informal_te", "formal_ön", "plural_maguk"],
            "special_features": ["agglutinative_morphology", "vowel_harmony", "case_system"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal with stress-timed rhythm. Fixed first-syllable stress. Vowel length is phonemic."
            )
        },

        # Scandinavian Languages
        "da-DK": {
            "name": "Danish",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.PARTIAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["da-DK-ChristelNeural", "da-DK-JeppeNeural"],
            "formality_levels": ["informal_du", "formal_De"],
            "special_features": ["stød_glottalization", "compound_words", "gender_system"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal but has 'stød' (glottal stop/creaky voice). First syllable stress typical. Complex vowel system."
            )
        },

        "fi-FI": {
            "name": "Finnish",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.PARTIAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["fi-FI-SelmaNeural", "fi-FI-HarriNeural"],
            "formality_levels": ["informal_sinä", "formal_te"],
            "special_features": ["agglutinative_morphology", "vowel_harmony", "consonant_gradation"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal with syllable-timed rhythm. Fixed first-syllable stress. Vowel and consonant length phonemic."
            )
        },

        "is-IS": {
            "name": "Icelandic",
            "speech_recognition": FeatureSupport.PARTIAL,
            "pronunciation_assessment": FeatureSupport.EXPERIMENTAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.PARTIAL,
            "content_generation": FeatureSupport.PARTIAL,
            "tts_voices": ["is-IS-GudrunNeural", "is-IS-GunnarNeural"],
            "formality_levels": ["informal_þú", "formal_þér"],
            "special_features": ["case_system", "grammatical_gender", "archaic_features"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal with stress-timed rhythm. First syllable stress. Preserves Old Norse phonological features."
            )
        },

        # High Priority - Major Global Languages
        "ar-SA": {
            "name": "Arabic (Modern Standard)",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.FULL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["ar-SA-ZariyahNeural", "ar-SA-HamedNeural"],
            "formality_levels": ["informal", "formal", "classical"],
            "special_features": ["arabic_script", "root_pattern_morphology", "diglossia", "emphatic_consonants"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal. Stress patterns vary by dialect. Pharyngeal and emphatic consonants affect surrounding vowels."
            )
        },

        "ru-RU": {
            "name": "Russian",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.FULL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["ru-RU-SvetlanaNeural", "ru-RU-DmitryNeural"],
            "formality_levels": ["informal_ты", "formal_Вы"],
            "special_features": ["cyrillic_script", "case_system", "aspect_system", "palatalization"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal with stress-timed rhythm. Lexical stress is mobile and unpredictable. Vowel reduction in unstressed syllables."
            )
        },

        "hi-IN": {
            "name": "Hindi",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.FULL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["hi-IN-SwaraNeural", "hi-IN-MadhurNeural"],
            "formality_levels": ["informal_tum", "formal_aap"],
            "special_features": ["devanagari_script", "retroflex_consonants", "aspiration_contrast", "nasalization"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal. Stress typically on penultimate or initial syllable. Phonemic aspiration and retroflex consonants."
            )
        },

        "bn-BD": {
            "name": "Bengali",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.PARTIAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["bn-BD-NabanitaNeural", "bn-BD-PradeepNeural"],
            "formality_levels": ["informal_tumi", "formal_apni"],
            "special_features": ["bengali_script", "vowel_harmony", "retroflex_consonants", "nasalization"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal. Initial syllable stress. Eastern Indo-Aryan language with rich vowel system."
            )
        },

        "tr-TR": {
            "name": "Turkish",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.FULL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["tr-TR-EmelNeural", "tr-TR-AhmetNeural"],
            "formality_levels": ["informal_sen", "formal_siz"],
            "special_features": ["agglutinative_morphology", "vowel_harmony", "no_grammatical_gender"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal with syllable-timed rhythm. Final syllable stress. Eight-vowel system with front-back harmony."
            )
        },

        "fa-IR": {
            "name": "Persian (Farsi)",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.PARTIAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["fa-IR-DilaraNeural", "fa-IR-FaridNeural"],
            "formality_levels": ["informal_to", "formal_shoma"],
            "special_features": ["persian_script", "ezafe_construction", "stress_final", "no_grammatical_gender"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal. Final syllable stress. Persian-Arabic script written right-to-left. Subject-object-verb word order."
            )
        },

        "ur-PK": {
            "name": "Urdu",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.PARTIAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["ur-PK-UzmaNeural", "ur-PK-AsadNeural"],
            "formality_levels": ["informal_tum", "formal_aap"],
            "special_features": ["perso_arabic_script", "retroflex_consonants", "aspiration_contrast", "nasalization"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal. Mutually intelligible with Hindi but uses Perso-Arabic script. Stress typically on penultimate syllable."
            )
        },

        "id-ID": {
            "name": "Indonesian",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.FULL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["id-ID-GadisNeural", "id-ID-ArdiNeural"],
            "formality_levels": ["informal", "formal"],
            "special_features": ["latin_script", "no_grammatical_gender", "simple_morphology", "reduplication"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal with syllable-timed rhythm. Penultimate syllable stress. One of the easiest languages grammatically."
            )
        },

        # Strategic - Under-represented Regions
        "he-IL": {
            "name": "Hebrew",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.PARTIAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["he-IL-HilaNeural", "he-IL-AvriNeural"],
            "formality_levels": ["informal", "formal"],
            "special_features": ["hebrew_script", "root_consonant_system", "vowel_pointing", "modern_revival"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal. Primary stress typically on final syllable in modern Hebrew. Semitic root-pattern morphology."
            )
        },

        "uk-UA": {
            "name": "Ukrainian",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.PARTIAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["uk-UA-PolinaNeural", "uk-UA-OstapNeural"],
            "formality_levels": ["informal_ти", "formal_Ви"],
            "special_features": ["cyrillic_script", "case_system", "palatalization", "vowel_reduction"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal with stress-timed rhythm. Lexical stress is mobile. Distinctive from Russian in phonology and vocabulary."
            )
        },

        "km-KH": {
            "name": "Khmer (Cambodian)",
            "speech_recognition": FeatureSupport.PARTIAL,
            "pronunciation_assessment": FeatureSupport.EXPERIMENTAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.PARTIAL,
            "content_generation": FeatureSupport.PARTIAL,
            "tts_voices": ["km-KH-SreymomNeural", "km-KH-PisethNeural"],
            "formality_levels": ["informal", "formal", "religious"],
            "special_features": ["khmer_script", "no_spaces_between_words", "register_distinction", "sanskrit_pali_influence"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal but has breathy/modal voice register distinction. Syllable-timed. Complex vowel system with diphthongs."
            )
        },

        "si-LK": {
            "name": "Sinhala",
            "speech_recognition": FeatureSupport.PARTIAL,
            "pronunciation_assessment": FeatureSupport.EXPERIMENTAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.PARTIAL,
            "content_generation": FeatureSupport.PARTIAL,
            "tts_voices": ["si-LK-ThiliniNeural", "si-LK-SameeraNeural"],
            "formality_levels": ["informal", "formal", "literary"],
            "special_features": ["sinhala_script", "prenasalized_stops", "retroflex_consonants", "pali_influence"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal. Stress typically on first syllable. Indo-Aryan language with unique script and Dravidian influence."
            )
        },

        "ne-NP": {
            "name": "Nepali",
            "speech_recognition": FeatureSupport.PARTIAL,
            "pronunciation_assessment": FeatureSupport.EXPERIMENTAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.PARTIAL,
            "content_generation": FeatureSupport.PARTIAL,
            "tts_voices": ["ne-NP-HemkalaNeural", "ne-NP-SagarNeural"],
            "formality_levels": ["informal_timi", "formal_tapai"],
            "special_features": ["devanagari_script", "retroflex_consonants", "aspiration_contrast", "honorifics"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal. Stress typically on first syllable. Indo-Aryan language closely related to Hindi."
            )
        },

        "mn-MN": {
            "name": "Mongolian",
            "speech_recognition": FeatureSupport.PARTIAL,
            "pronunciation_assessment": FeatureSupport.EXPERIMENTAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.PARTIAL,
            "content_generation": FeatureSupport.PARTIAL,
            "tts_voices": ["mn-MN-YesuiNeural", "mn-MN-BataaNeural"],
            "formality_levels": ["informal_chi", "formal_ta"],
            "special_features": ["cyrillic_script", "vowel_harmony", "agglutinative_morphology", "traditional_script"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal. First syllable stress. Mongolic language with front-back vowel harmony system."
            )
        },

        "am-ET": {
            "name": "Amharic",
            "speech_recognition": FeatureSupport.PARTIAL,
            "pronunciation_assessment": FeatureSupport.EXPERIMENTAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.PARTIAL,
            "content_generation": FeatureSupport.PARTIAL,
            "tts_voices": ["am-ET-MekdesNeural", "am-ET-AmehaNeural"],
            "formality_levels": ["informal_ante_anchi", "formal_esachew"],
            "special_features": ["geez_script", "ejective_consonants", "gemination", "root_pattern_morphology"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal. Stress patterns variable. Semitic language with unique Ethiopic syllabary (Ge'ez script)."
            )
        },

        "tl-PH": {
            "name": "Tagalog (Filipino)",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.PARTIAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["tl-PH-BlessicaNeural", "tl-PH-AngeloNeural"],
            "formality_levels": ["informal_ikaw", "formal_kayo"],
            "special_features": ["latin_script", "verb_focus_system", "reduplication", "spanish_loanwords"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal. Stress is phonemic and can distinguish word meanings. Penultimate syllable stress most common."
            )
        },

        # Regional Variants
        "pt-BR": {
            "name": "Portuguese (Brazil)",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.FULL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["pt-BR-FranciscaNeural", "pt-BR-AntonioNeural"],
            "formality_levels": ["informal_você", "formal_o_senhor_a_senhora"],
            "special_features": ["open_vowels", "gerund_usage", "você_dominant", "regional_variants"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal with syllable-timed rhythm. Brazilian variant has clearer vowel pronunciation than European Portuguese."
            )
        },

        "es-MX": {
            "name": "Spanish (Mexico)",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.FULL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["es-MX-DaliaNeural", "es-MX-JorgeNeural"],
            "formality_levels": ["informal_tú", "formal_usted", "plural_ustedes"],
            "special_features": ["seseo", "nahuatl_loanwords", "distinctive_intonation", "no_vosotros"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal. Mexican variant uses ustedes for plural you (no vosotros). Distinctive intonation patterns."
            )
        },

        "es-US": {
            "name": "Spanish (United States)",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.FULL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["es-US-PalomaNeural", "es-US-AlonsoNeural"],
            "formality_levels": ["informal_tú", "formal_usted"],
            "special_features": ["code_switching", "english_loanwords", "regional_diversity", "heritage_speakers"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal. US Spanish reflects diverse Latin American origins with code-switching and Anglicisms."
            )
        },

        "en-GB": {
            "name": "English (UK)",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.FULL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["en-GB-SoniaNeural", "en-GB-RyanNeural"],
            "formality_levels": ["casual", "neutral", "formal"],
            "special_features": ["received_pronunciation", "non_rhotic", "different_vocabulary", "spelling_differences"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal. RP accent is non-rhotic. Different intonation patterns from American English."
            )
        },

        "en-AU": {
            "name": "English (Australia)",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.FULL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["en-AU-NatashaNeural", "en-AU-WilliamNeural"],
            "formality_levels": ["casual", "neutral", "formal"],
            "special_features": ["high_rising_terminal", "distinctive_vowels", "slang", "british_spelling"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal. Australian English has distinctive vowel shifts and rising intonation in statements."
            )
        },

        "fr-CA": {
            "name": "French (Canada)",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.FULL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["fr-CA-SylvieNeural", "fr-CA-AntoineNeural"],
            "formality_levels": ["informal_tu", "formal_vous"],
            "special_features": ["archaic_vocabulary", "english_loanwords", "distinctive_pronunciation", "joual"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal. Quebec French preserves older pronunciation features. Distinctive from European French."
            )
        },

        "zh-TW": {
            "name": "Chinese (Traditional - Taiwan)",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.PARTIAL,
            "tone_detection": FeatureSupport.EXPERIMENTAL,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["zh-TW-HsiaoChenNeural", "zh-TW-YunJheNeural"],
            "formality_levels": ["casual", "neutral", "formal"],
            "special_features": ["traditional_characters", "zhuyin_phonetic_system", "taiwanese_hokkien_influence"],
            "tone_system": ToneSystem(
                type=ToneSystemType.LEXICAL,
                scope=ToneScope.SYLLABLE,
                number_of_tones=5,
                tone_patterns=["Tone 1: High level (55)", "Tone 2: Rising (35)", "Tone 3: Low dipping (214)", "Tone 4: Falling (51)", "Neutral tone"],
                has_tone_sandhi=True,
                sandhi_complexity="moderate",
                contour_tones=True,
                register_tones=False,
                notes="Same tonal system as Mandarin but uses traditional characters. Taiwan Mandarin has slight pronunciation differences."
            )
        },

        "zh-HK": {
            "name": "Chinese (Cantonese - Hong Kong)",
            "speech_recognition": FeatureSupport.EXPERIMENTAL,
            "pronunciation_assessment": FeatureSupport.EXPERIMENTAL,
            "tone_detection": FeatureSupport.EXPERIMENTAL,
            "text_analysis": FeatureSupport.PARTIAL,
            "content_generation": FeatureSupport.PARTIAL,
            "tts_voices": ["zh-HK-HiuMaanNeural", "zh-HK-WanLungNeural"],
            "formality_levels": ["casual", "neutral", "formal"],
            "special_features": ["traditional_characters", "jyutping_romanization", "entering_tones", "english_loanwords"],
            "tone_system": ToneSystem(
                type=ToneSystemType.LEXICAL,
                scope=ToneScope.SYLLABLE,
                number_of_tones=6,
                tone_patterns=["Tone 1: High level (55)", "Tone 2: High rising (25)", "Tone 3: Mid level (33)", "Tone 4: Low falling (21)", "Tone 5: Low rising (23)", "Tone 6: Low level (22)"],
                has_tone_sandhi=False,
                sandhi_complexity="minimal",
                contour_tones=True,
                register_tones=False,
                downdrift=False,
                notes="Six tones plus three entering tones (high/mid/low). More complex than Mandarin."
            )
        },

        # European Gaps
        "ca-ES": {
            "name": "Catalan",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.PARTIAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["ca-ES-JoanaNeural", "ca-ES-EnricNeural"],
            "formality_levels": ["informal_tu", "formal_vostè"],
            "special_features": ["latin_script", "vowel_reduction", "gemination", "regional_variants"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal with syllable-timed rhythm. Romance language with distinct identity from Spanish."
            )
        },

        "bg-BG": {
            "name": "Bulgarian",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.PARTIAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["bg-BG-KalinaNeural", "bg-BG-BorislavNeural"],
            "formality_levels": ["informal_ti", "formal_Vie"],
            "special_features": ["cyrillic_script", "no_case_system", "definite_article_suffix", "verb_aspects"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal. South Slavic language. Lost case system but retained definite articles as suffixes."
            )
        },

        "hr-HR": {
            "name": "Croatian",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.PARTIAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["hr-HR-GabrijelaNeural", "hr-HR-SreckoNeural"],
            "formality_levels": ["informal_ti", "formal_Vi"],
            "special_features": ["latin_script", "case_system", "pitch_accent_dialects", "digraphs"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal standard but some dialects have pitch accent. Uses Latin script unlike Serbian Cyrillic."
            )
        },

        "et-EE": {
            "name": "Estonian",
            "speech_recognition": FeatureSupport.PARTIAL,
            "pronunciation_assessment": FeatureSupport.EXPERIMENTAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.PARTIAL,
            "content_generation": FeatureSupport.PARTIAL,
            "tts_voices": ["et-EE-AnuNeural", "et-EE-KertNeural"],
            "formality_levels": ["informal_sina", "formal_teie"],
            "special_features": ["agglutinative_morphology", "vowel_length_distinction", "consonant_gradation", "finno_ugric"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal. First syllable stress. Three-way vowel and consonant length distinctions. Related to Finnish."
            )
        },

        "lv-LV": {
            "name": "Latvian",
            "speech_recognition": FeatureSupport.PARTIAL,
            "pronunciation_assessment": FeatureSupport.EXPERIMENTAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.PARTIAL,
            "content_generation": FeatureSupport.PARTIAL,
            "tts_voices": ["lv-LV-EveritaNeural", "lv-LV-NilsNeural"],
            "formality_levels": ["informal_tu", "formal_jūs"],
            "special_features": ["latin_script", "case_system", "pitch_accent", "vowel_length_distinction"],
            "tone_system": ToneSystem(
                type=ToneSystemType.PITCH_ACCENT,
                scope=ToneScope.SYLLABLE,
                number_of_tones=3,
                tone_patterns=["Level tone", "Falling tone", "Broken (glottalized) tone"],
                has_tone_sandhi=False,
                notes="Three-way pitch accent system with distinctive broken tone (stød-like). Baltic language related to Lithuanian."
            )
        },

        "eu-ES": {
            "name": "Basque",
            "speech_recognition": FeatureSupport.PARTIAL,
            "pronunciation_assessment": FeatureSupport.EXPERIMENTAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.PARTIAL,
            "content_generation": FeatureSupport.PARTIAL,
            "tts_voices": ["eu-ES-AinhoaNeural", "eu-ES-AnderNeural"],
            "formality_levels": ["informal_hi", "formal_zu"],
            "special_features": ["language_isolate", "ergative_alignment", "agglutinative_morphology", "unique_grammar"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal. Language isolate with no known relatives. Unique ergative-absolutive case system."
            )
        },

        "cy-GB": {
            "name": "Welsh",
            "speech_recognition": FeatureSupport.PARTIAL,
            "pronunciation_assessment": FeatureSupport.EXPERIMENTAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.PARTIAL,
            "content_generation": FeatureSupport.PARTIAL,
            "tts_voices": ["cy-GB-NiaNeural", "cy-GB-AledNeural"],
            "formality_levels": ["informal_ti", "formal_chi"],
            "special_features": ["celtic_language", "initial_consonant_mutation", "vso_word_order", "revival_language"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal. Celtic language with complex consonant mutations. Penultimate syllable stress. Growing revival movement."
            )
        },

        # Additional Asian Languages
        "ms-MY": {
            "name": "Malay (Malaysia)",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.PARTIAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["ms-MY-YasminNeural", "ms-MY-OsmanNeural"],
            "formality_levels": ["informal", "formal"],
            "special_features": ["latin_script", "simple_morphology", "reduplication", "loanword_integration"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal with syllable-timed rhythm. Very similar to Indonesian. No grammatical gender or verb conjugation."
            )
        },

        "gu-IN": {
            "name": "Gujarati",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.PARTIAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["gu-IN-DhwaniNeural", "gu-IN-NiranjanNeural"],
            "formality_levels": ["informal_tame", "formal_aap"],
            "special_features": ["gujarati_script", "retroflex_consonants", "aspiration_contrast", "sanskrit_influence"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal. Indo-Aryan language with unique script (similar to Devanagari but distinct). First syllable stress."
            )
        },

        "mr-IN": {
            "name": "Marathi",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.PARTIAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["mr-IN-AarohiNeural", "mr-IN-ManoharNeural"],
            "formality_levels": ["informal_tu", "formal_aap"],
            "special_features": ["devanagari_script", "retroflex_consonants", "aspiration_contrast", "three_genders"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal. Indo-Aryan language using Devanagari. Three grammatical genders (masculine, feminine, neuter)."
            )
        },

        "kn-IN": {
            "name": "Kannada",
            "speech_recognition": FeatureSupport.FULL,
            "pronunciation_assessment": FeatureSupport.PARTIAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.FULL,
            "content_generation": FeatureSupport.FULL,
            "tts_voices": ["kn-IN-SapnaNeural", "kn-IN-GaganNeural"],
            "formality_levels": ["informal_ninu", "formal_nivu"],
            "special_features": ["kannada_script", "retroflex_consonants", "gemination", "dravidian_grammar"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal. Dravidian language with script similar to Telugu. Initial syllable stress typical."
            )
        },

        # Middle East
        "ku-TR": {
            "name": "Kurdish (Kurmanji)",
            "speech_recognition": FeatureSupport.PARTIAL,
            "pronunciation_assessment": FeatureSupport.EXPERIMENTAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.PARTIAL,
            "content_generation": FeatureSupport.PARTIAL,
            "tts_voices": ["ku-TR-AmeliaNeural", "ku-TR-BervanNeural"],
            "formality_levels": ["informal_tu", "formal_hun"],
            "special_features": ["latin_script", "ergative_alignment", "gender_system", "iranian_language"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal. Northwestern Iranian language. Uses Latin script (unlike Sorani which uses Arabic script)."
            )
        },

        "ps-AF": {
            "name": "Pashto",
            "speech_recognition": FeatureSupport.PARTIAL,
            "pronunciation_assessment": FeatureSupport.EXPERIMENTAL,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.PARTIAL,
            "content_generation": FeatureSupport.PARTIAL,
            "tts_voices": ["ps-AF-LatifaNeural", "ps-AF-GulNawazNeural"],
            "formality_levels": ["informal_ta", "formal_taso"],
            "special_features": ["perso_arabic_script", "retroflex_consonants", "split_ergativity", "sov_word_order"],
            "tone_system": ToneSystem(
                type=ToneSystemType.NONE,
                scope=ToneScope.WORD,
                number_of_tones=0,
                tone_patterns=[],
                notes="Non-tonal. Eastern Iranian language with split ergativity. Stress typically on final syllable."
            )
        },
    }

    @staticmethod
    def get_language_config(language_code: str) -> Optional[dict]:
        """Get configuration for a specific language"""
        return LanguageConfig.LANGUAGE_SUPPORT.get(language_code)

    @staticmethod
    def is_feature_available(language_code: str, feature: str) -> FeatureSupport:
        """Check if a feature is available for a language"""
        config = LanguageConfig.get_language_config(language_code)
        if not config:
            return FeatureSupport.UNAVAILABLE
        return config.get(feature, FeatureSupport.UNAVAILABLE)

    @staticmethod
    def get_supported_languages() -> List[str]:
        """Get list of all supported language codes"""
        return list(LanguageConfig.LANGUAGE_SUPPORT.keys())

    @staticmethod
    def get_languages_by_tone_type(tone_type: ToneSystemType) -> List[str]:
        """Get all languages with a specific tone system type"""
        return [
            code for code, config in LanguageConfig.LANGUAGE_SUPPORT.items()
            if config["tone_system"].type == tone_type
        ]

    @staticmethod
    def supports_tones(language_code: str) -> bool:
        """Check if language has a tonal system"""
        config = LanguageConfig.get_language_config(language_code)
        if not config:
            return False
        return config["tone_system"].type in [
            ToneSystemType.LEXICAL,
            ToneSystemType.GRAMMATICAL,
            ToneSystemType.PITCH_ACCENT
        ]

    @staticmethod
    def has_tone_sandhi(language_code: str) -> bool:
        """Check if language has tone sandhi (tone changes in context)"""
        config = LanguageConfig.get_language_config(language_code)
        if not config:
            return False
        return config["tone_system"].has_tone_sandhi

    @staticmethod
    def get_tone_system(language_code: str) -> Optional[ToneSystem]:
        """Get detailed tone system configuration"""
        config = LanguageConfig.get_language_config(language_code)
        if not config:
            return None
        return config["tone_system"]

    @staticmethod
    def validate_language_request(
        language_code: str,
        feature: str,
        min_support_level: FeatureSupport = FeatureSupport.EXPERIMENTAL
    ) -> tuple[bool, str]:
        """
        Validate if a language can be used for a specific feature
        Returns (is_valid, message)
        """
        config = LanguageConfig.get_language_config(language_code)
        if not config:
            return False, f"Language {language_code} is not supported"

        support_level = config.get(feature, FeatureSupport.UNAVAILABLE)

        support_order = [
            FeatureSupport.UNAVAILABLE,
            FeatureSupport.EXPERIMENTAL,
            FeatureSupport.PARTIAL,
            FeatureSupport.FULL
        ]

        if support_order.index(support_level) < support_order.index(min_support_level):
            return False, f"{feature} is {support_level.value} for {config['name']}"

        if support_level == FeatureSupport.EXPERIMENTAL:
            return True, f"Warning: {feature} for {config['name']} is experimental and may not be accurate"

        return True, f"{feature} is supported for {config['name']}"

    @staticmethod
    def get_available_voices(language_code: str) -> List[str]:
        """Get available TTS voices for a language"""
        config = LanguageConfig.get_language_config(language_code)
        if not config:
            return []
        return config.get("tts_voices", [])
