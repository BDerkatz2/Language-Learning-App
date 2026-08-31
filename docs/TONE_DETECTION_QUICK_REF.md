# Quick Reference: Tonal Language Implementation

## Language Codes Quick Lookup

```python
TONAL_LANGUAGES = {
    # Asian Tonal Languages
    "zh-CN": "Mandarin (5 tones + sandhi)",
    "zh-HK": "Cantonese (6 tones)",
    "vi-VN": "Vietnamese (6 tones)",
    "th-TH": "Thai (5 tones)",
    "lo-LA": "Lao (6 tones)",
    "my-MM": "Burmese (3 tones + phonation)",
    "hmn": "Hmong (8 tones)",
    "mni": "Meitei (3 tones)",
    "hak": "Hakka (6 tones + sandhi)",
    "pa-IN": "Punjabi (3 tones)",
    
    # African Tonal Languages
    "yo-NG": "Yoruba (3 level tones + downdrift)",
    "ig-NG": "Igbo (2 tones + downstep)",
    "ee-GH": "Ewe (2 tones)",
    "lg-UG": "Luganda (2 tones, mora-based)",
    "zu-ZA": "Zulu (2 tones + depressor consonants)",
    "ha-NG": "Hausa (3 tones)",
    "ln-CD": "Lingála (2 tones)",
    "bm-ML": "Bambara (2 tones)",
    
    # American Tonal Languages
    "nv-US": "Navajo (2 tones)",
}

PITCH_ACCENT_LANGUAGES = {
    "sv-SE": "Swedish (2 accents)",
    "nb-NO": "Norwegian (2 accents)",
    "sr-RS": "Serbo-Croatian (4 accents)",
    "lt-LT": "Lithuanian (3 accents)",
    "chr-US": "Cherokee (pitch accent)",
}
```

## Common Tone Notation Systems

### Chao Tone Letters (Pitch Height)
```
5 = highest pitch
4 = high
3 = mid
2 = low
1 = lowest

Examples:
55 = high level
35 = rising (low-mid to high)
51 = falling (high to lowest)
214 = dipping (low, dip, mid-high)
```

### H/M/L Notation (African Languages)
```
H = High tone
M = Mid tone
L = Low tone
!H = Downstepped high (H that's been lowered)
↓H = Downstepped high (alternative notation)
```

## Quick API Examples

### Example 1: Basic Tone Detection
```python
from app.services.speech_service import SpeechService

service = SpeechService()

# Mandarin tone detection
result = await service.detect_tone(
    audio_data=audio_bytes,
    language="zh-CN",
    reference_text="妈妈骂马",  # mā ma mà mǎ
    expected_tones=["55", "0", "51", "214"]
)
```

### Example 2: Check Support Level
```python
from app.core.language_config import LanguageConfig, FeatureSupport

config = LanguageConfig.get_language_config("vi-VN")
print(config["tone_detection"])  # FeatureSupport.EXPERIMENTAL
print(config["tone_system"].number_of_tones)  # 6
```

### Example 3: Get All Mora-Based Languages
```python
from app.core.language_config import ToneScope
from app.services.tone_detection_service import ToneDetectionService

mora_langs = ToneDetectionService.get_languages_by_tone_scope(ToneScope.MORA)
# Returns: ["lg-UG"] (Luganda)
```

### Example 4: Check for Tone Sandhi
```python
from app.core.language_config import LanguageConfig

has_sandhi = LanguageConfig.has_tone_sandhi("zh-CN")  # True
sandhi_complexity = LanguageConfig.get_tone_system("zh-CN").sandhi_complexity  # "complex"
```

## Tone System Complexity Matrix

| Language | Tones | Sandhi | Scope | Difficulty |
|----------|-------|--------|-------|------------|
| Mandarin | 5 | Complex | Syllable | ⭐⭐⭐⭐ |
| Cantonese | 6 | Simple | Syllable | ⭐⭐⭐⭐⭐ |
| Vietnamese | 6 | None | Syllable | ⭐⭐⭐⭐ |
| Thai | 5 | None | Syllable | ⭐⭐⭐ |
| Yoruba | 3 | Moderate | Syllable | ⭐⭐⭐ |
| Igbo | 2 | Complex | Syllable | ⭐⭐⭐⭐ |
| Punjabi | 3 | None | Syllable | ⭐⭐ |
| Swedish | 2 | None | Word | ⭐⭐ |

## Common Pitfalls and Solutions

### Pitfall 1: Not Checking Support Level
❌ **Wrong:**
```python
result = await service.detect_tone(audio, "en-US", "hello")
# Crashes or returns error - English isn't tonal!
```

✅ **Correct:**
```python
if LanguageConfig.supports_tones("en-US"):
    result = await service.detect_tone(...)
else:
    return {"error": "Language doesn't support tones"}
```

### Pitfall 2: Ignoring Dialectal Variation
❌ **Wrong:**
```python
# Assuming all Vietnamese has 6 tones
expected_tones = [1, 2, 3, 4, 5, 6]
```

✅ **Correct:**
```python
config = LanguageConfig.get_language_config("vi-VN")
# Note: config["tone_system"].notes mentions Northern vs. Southern dialect differences
# Southern Vietnamese merges two tones (5 total)
```

### Pitfall 3: Confusing Tone Types
❌ **Wrong:**
```python
# Treating pitch accent like lexical tones
result = await service.detect_tone(
    audio, "sv-SE", "anden",
    expected_tones=["1", "2"]  # Wrong notation!
)
```

✅ **Correct:**
```python
# Swedish uses pitch accent (accent 1 vs. accent 2)
tone_info = await service.get_tone_system_info("sv-SE")
# Use appropriate analysis for pitch accent languages
```

### Pitfall 4: Not Handling Sandhi
❌ **Wrong:**
```python
# Expecting citation tones in connected speech
result = await service.detect_tone(
    audio, "zh-CN", "你好",
    expected_tones=["214", "214"]  # Won't match!
)
```

✅ **Correct:**
```python
# Mandarin third tone becomes rising before another third tone
result = await service.detect_tone(
    audio, "zh-CN", "你好",
    expected_tones=["35", "214"]  # Accounts for sandhi
)

# Or let the system handle sandhi automatically
result = await service.detect_tone(
    audio, "zh-CN", "你好"
    # System knows about sandhi from language config
)
```

## Feature Flags for Production

```python
# In your config
TONE_DETECTION_SETTINGS = {
    "allow_experimental": True,  # Enable experimental languages
    "require_min_confidence": 0.7,  # Minimum confidence threshold
    "enable_sandhi_detection": True,  # Automatically detect tone sandhi
    "compare_with_native": False,  # Requires native speaker database
}
```

## Testing Checklist

- [ ] Validate language code exists
- [ ] Check tone_detection support level
- [ ] Handle EXPERIMENTAL warning messages
- [ ] Test with citation tones and sandhi tones
- [ ] Test dialectal variations if applicable
- [ ] Verify tone scope (syllable/mora/word)
- [ ] Check for phonation contrasts
- [ ] Test downdrift for African languages
- [ ] Handle pitch accent vs. lexical tone distinction

## Maintenance Notes

### When Adding New Language:
1. Research tone system thoroughly
2. Document in `LANGUAGE_SUPPORT` dict
3. Create `ToneSystem` dataclass
4. Add to appropriate category
5. Test with native speaker audio
6. Document dialectal variations
7. Set appropriate `FeatureSupport` level
8. Add to documentation

### When Updating Existing Language:
1. Check for new linguistic research
2. Update tone patterns if needed
3. Adjust support level based on testing
4. Document changes in CHANGELOG
5. Update accuracy metrics

---

**Quick Links:**
- Full Documentation: `/docs/TONAL_LANGUAGE_SUPPORT.md`
- Language Config: `/backend/app/core/language_config.py`
- Tone Detection Service: `/backend/app/services/tone_detection_service.py`
- Speech Service API: `/backend/app/services/speech_service.py`
