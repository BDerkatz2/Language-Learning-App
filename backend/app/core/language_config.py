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
        
        # === NON-TONAL LANGUAGES ===
        
        "yua-MX": {
            "name": "Yucatec Maya",
            "speech_recognition": FeatureSupport.EXPERIMENTAL,
            "pronunciation_assessment": FeatureSupport.UNAVAILABLE,
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.EXPERIMENTAL,
            "content_generation": FeatureSupport.EXPERIMENTAL,
            "tts_voices": [],
            "formality_levels": ["neutral"],
            "special_features": ["latin_script", "glottalized_consonants", "mayan_hieroglyphs"],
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
            "tone_detection": FeatureSupport.UNAVAILABLE,
            "text_analysis": FeatureSupport.EXPERIMENTAL,
            "content_generation": FeatureSupport.EXPERIMENTAL,
            "tts_voices": [],
            "formality_levels": ["neutral"],
            "special_features": ["latin_script", "agglutinative_morphology", "ejective_consonants"],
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
