# Tonal Language Support System

## Overview

This language learning app now includes comprehensive support for **tonal languages**, **pitch accent languages**, and **non-tonal languages** with a sophisticated linguistic framework that handles:

- **Lexical vs. grammatical tones**
- **Syllable-level vs. word-level vs. mora-level tones**
- **Pitch accent systems**
- **Tone sandhi (contextual tone changes)**
- **Phonation contrasts (breathy, creaky voice)**
- **Downdrift and tone terracing**

## Supported Languages (35+)

### 🎵 Tonal Languages - Asia

| Language | Code | Tones | Type | Sandhi | Support Level |
|----------|------|-------|------|--------|---------------|
| **Mandarin Chinese** | zh-CN | 5 (4 + neutral) | Lexical, syllable | Complex | ✅ FULL |
| **Cantonese** | zh-HK | 6 | Lexical, syllable | Simple | ⚠️ EXPERIMENTAL |
| **Vietnamese** | vi-VN | 6 (5 in South) | Lexical, syllable | None | ⚠️ EXPERIMENTAL |
| **Thai** | th-TH | 5 | Lexical, syllable | None | ⚠️ EXPERIMENTAL |
| **Lao** | lo-LA | 6 | Lexical, syllable | None | ⚠️ EXPERIMENTAL |
| **Burmese** | my-MM | 3 + phonation | Lexical, syllable | Moderate | ⚠️ EXPERIMENTAL |
| **Hmong (White)** | hmn | 8 | Lexical, syllable | None | ⚠️ EXPERIMENTAL |
| **Meitei (Manipuri)** | mni | 3 | Lexical, syllable | None | ⚠️ EXPERIMENTAL |
| **Hakka (Sixian)** | hak | 6 | Lexical, syllable | Moderate | ⚠️ EXPERIMENTAL |
| **Punjabi** | pa-IN | 3 | Lexical, syllable | None | 🔸 PARTIAL |

### 🎵 Tonal Languages - Africa

| Language | Code | Tones | Type | Downdrift | Support Level |
|----------|------|-------|------|-----------|---------------|
| **Yoruba** | yo-NG | 3 (H, M, L) | Lexical, syllable | Yes | ⚠️ EXPERIMENTAL |
| **Igbo** | ig-NG | 2 (H, L) + downstep | Lexical, syllable | Yes | ⚠️ EXPERIMENTAL |
| **Ewe** | ee-GH | 2 (H, L) | Lexical, syllable | Yes | ⚠️ EXPERIMENTAL |
| **Luganda** | lg-UG | 2 (H, L) | Lexical, **mora** | Yes | ⚠️ EXPERIMENTAL |
| **Zulu** | zu-ZA | 2 (H, L) | Lexical, syllable | Yes | ⚠️ EXPERIMENTAL |
| **Hausa** | ha-NG | 3 (H, L, HL) | Lexical, syllable | Yes | ⚠️ EXPERIMENTAL |
| **Lingála** | ln-CD | 2 (H, L) | Lexical, syllable | Yes | ⚠️ EXPERIMENTAL |
| **Bambara** | bm-ML | 2 (H, L) | Lexical, syllable | No | ⚠️ EXPERIMENTAL |

### 🎵 Tonal Languages - Americas

| Language | Code | Tones | Type | Support Level |
|----------|------|-------|------|---------------|
| **Navajo** | nv-US | 2 (H, L) | Lexical, syllable | ⚠️ EXPERIMENTAL |

### 🎼 Pitch Accent Languages

| Language | Code | Patterns | Scope | Support Level |
|----------|------|----------|-------|---------------|
| **Swedish** | sv-SE | 2 (acute, grave) | Word | ✅ FULL |
| **Norwegian** | nb-NO | 2 (accent 1, 2) | Word | ✅ FULL |
| **Serbo-Croatian** | sr-RS | 4 (short/long × rising/falling) | Word | 🔸 PARTIAL |
| **Lithuanian** | lt-LT | 3 (acute, circumflex, short) | Syllable | 🔸 PARTIAL |
| **Cherokee** | chr-US | 2 | Syllable | ⚠️ EXPERIMENTAL |

### 🔇 Non-Tonal Languages

| Language | Code | Special Features | Support Level |
|----------|------|------------------|---------------|
| **English** | en-US | Stress-based prosody | ✅ FULL |
| **Yucatec Maya** | yua-MX | Glottalized consonants | ⚠️ EXPERIMENTAL |
| **Quechua** | qu-PE | Ejective consonants, stress | ⚠️ EXPERIMENTAL |

## Linguistic Features Supported

### 1. **Tone System Types**

#### Lexical Tones
Tone distinguishes word meaning (e.g., Mandarin 妈 mā "mother" vs. 马 mǎ "horse").

**Examples:**
- **Mandarin**: 5 tones (high, rising, dipping, falling, neutral)
- **Cantonese**: 6-9 tones depending on analysis
- **Vietnamese**: 6 tones (Northern), 5 (Southern)
- **Yoruba**: 3 level tones (H, M, L)

#### Grammatical Tones
Tone marks grammatical function (tense, aspect, negation).

**Examples:**
- **Yoruba**: Different tones mark different verb forms
- **Many African languages**: Tone patterns indicate grammatical categories

#### Pitch Accent
Only specific syllables carry pitch distinctions.

**Examples:**
- **Swedish/Norwegian**: Accent 1 vs. Accent 2
- **Serbo-Croatian**: 4 accent types
- **Japanese** (not yet implemented): High vs. Low pitch patterns

### 2. **Tone Scope**

#### Syllable-Level (Most Common)
Each syllable carries a tone independently.

**Languages:** Mandarin, Vietnamese, Thai, Yoruba, Igbo, Navajo

#### Mora-Level (Rare)
Tone applies to sub-syllable units.

**Languages:** Luganda, Japanese

#### Word-Level
Pitch pattern spans entire word.

**Languages:** Swedish, Norwegian, Serbo-Croatian

### 3. **Tone Sandhi (Contextual Changes)**

**Complex Sandhi:**
- **Mandarin**: Third tone becomes rising before another third tone
- **Igbo**: Extensive tone spreading and assimilation

**Moderate Sandhi:**
- **Burmese**: Reduced tone in unstressed syllables
- **Yoruba**: Automatic downstep (H → ↓H after L)
- **Hakka**: Tone changes in compounds

**Simple/None:**
- **Vietnamese**: No sandhi
- **Thai**: Tones remain stable

### 4. **Register vs. Contour Tones**

#### Register Tones (Level)
Static pitch height (High, Mid, Low).

**Examples:** Yoruba (H, M, L), Igbo (H, L)

#### Contour Tones (Moving)
Pitch changes within syllable (Rising, Falling, Dipping).

**Examples:** Mandarin (rising 35, falling 51), Vietnamese (dipping-rising 312)

**Mixed Systems:**
- **Mandarin**: Has both (high-level 55 AND rising 35)
- **Cantonese**: Multiple level and contour tones

### 5. **Phonation Contrasts**

Some languages use voice quality with tone:
- **Vietnamese**: Heavy tone has glottalization (creaky voice)
- **Burmese**: Creaky tone with laryngealization
- **Hmong**: Breathy vs. plain phonation

### 6. **Downdrift**

Progressive lowering of high tones in African languages:
- **Yoruba**: H tones get gradually lower
- **Igbo**: Downstep (!H) after L tones
- **Zulu**: Complex downdrift patterns

## Technical Implementation

### Architecture

```
┌─────────────────────────────────────┐
│   SpeechService (Main API)          │
│   - Pronunciation assessment        │
│   - Speech recognition              │
│   - Tone detection routing          │
└──────────┬──────────────────────────┘
           │
           ├──> AzureSpeechService
           │    (Azure Cognitive Services)
           │
           ├──> ClaudeService
           │    (AI-powered analysis)
           │
           └──> ToneDetectionService
                (Specialized tone analysis)
                    │
                    ├──> Lexical tone analyzer
                    ├──> Pitch accent analyzer
                    └──> Grammatical tone analyzer

┌─────────────────────────────────────┐
│   LanguageConfig (Configuration)    │
│   - 35+ languages                   │
│   - ToneSystem dataclasses          │
│   - Feature validation              │
└─────────────────────────────────────┘
```

### Tone Detection Flow

1. **Validation**: Check if language supports tone detection
2. **Recognition**: Use Azure Speech for audio-to-text
3. **Tone System Routing**: 
   - Lexical tones → `_analyze_lexical_tones()`
   - Pitch accent → `_analyze_pitch_accent()`
   - Grammatical tones → `_analyze_grammatical_tones()`
4. **AI Analysis**: Claude AI provides detailed linguistic feedback
5. **Response**: Structured JSON with accuracy scores and feedback

### Example API Response

```json
{
  "success": true,
  "tone_system_type": "lexical",
  "scope": "syllable",
  "recognized_text": "nǐ hǎo",
  "reference_text": "你好",
  "number_of_tones": 5,
  "tone_patterns": [
    "high-level (55)",
    "rising (35)",
    "low-dipping (214)",
    "falling (51)",
    "neutral"
  ],
  "has_tone_sandhi": true,
  "tone_analysis": {
    "syllable_1": {
      "expected_tone": "low-dipping (214)",
      "detected_tone": "rising (35)",
      "accuracy": 0.75,
      "feedback": "Tone sandhi applied correctly: third tone becomes rising before another third tone"
    },
    "syllable_2": {
      "expected_tone": "low-dipping (214)",
      "detected_tone": "low-dipping (214)",
      "accuracy": 0.95,
      "feedback": "Excellent tone production"
    }
  },
  "overall_accuracy": 85,
  "notes": "Third tone sandhi: becomes rising before another third tone."
}
```

## Usage Examples

### 1. Detect Tone in Mandarin

```python
from app.services.speech_service import SpeechService

speech_service = SpeechService()

result = await speech_service.detect_tone(
    audio_data=audio_bytes,
    language="zh-CN",
    reference_text="你好",
    expected_tones=["214", "214"]  # Both are third tone
)

print(result["tone_analysis"])
```

### 2. Get Tone System Information

```python
tone_info = await speech_service.get_tone_system_info("vi-VN")

# Returns:
{
  "language": "Vietnamese",
  "type": "lexical",
  "description": "Northern: 6 tones. Southern: 5 tones (heavy/dipping merged)...",
  "complexity": {
    "number_of_tones": 6,
    "scope": "syllable",
    "has_contours": true,
    "has_registers": true,
    "tone_sandhi": "none",
    "phonation": true
  },
  "patterns": [
    "level (33)",
    "falling (21)",
    "rising (35)",
    "dipping-rising (312)",
    "high-rising (45)",
    "heavy (21ˀ)"
  ]
}
```

### 3. Compare with Native Speaker

```python
comparison = await speech_service.compare_with_native(
    learner_audio=learner_bytes,
    native_audio=native_bytes,
    language="th-TH",
    reference_text="สวัสดี"
)

print(comparison["comparison"])  # Detailed feedback
```

### 4. Check Feature Availability

```python
from app.core.language_config import LanguageConfig

# Check if tone detection is available
is_valid, message = LanguageConfig.validate_language_request(
    language_code="hmn",
    feature="tone_detection",
    min_support_level=FeatureSupport.EXPERIMENTAL
)

if is_valid:
    # Proceed with tone detection
    pass
else:
    print(message)  # "Tone detection is unavailable for Hmong"
```

### 5. Get Languages by Tone Type

```python
from app.core.language_config import ToneSystemType

# Get all pitch accent languages
pitch_accent_langs = LanguageConfig.get_languages_by_tone_type(
    ToneSystemType.PITCH_ACCENT
)
# Returns: ["sr-RS", "nb-NO", "sv-SE", "lt-LT", "chr-US"]

# Get all languages with tone sandhi
sandhi_langs = ToneDetectionService.get_languages_with_tone_sandhi()
# Returns: ["zh-CN", "my-MM", "hak", "yo-NG", "ig-NG", ...]
```

## Accuracy and Limitations

### ✅ High Accuracy (FULL Support)
- **Mandarin Chinese**: Best support, full tone sandhi handling
- **Major European languages**: English, Spanish, French, German
- **Norwegian/Swedish**: Good pitch accent detection

### 🔸 Moderate Accuracy (PARTIAL Support)
- **Cantonese**: Good recognition, complex tone system
- **Punjabi**: Emerging tone system, reasonable accuracy
- **Serbo-Croatian**: Pitch accent detection partially implemented

### ⚠️ Experimental/Limited Accuracy
- **Southeast Asian tones** (Thai, Vietnamese, Lao): Azure support varies
- **African tonal languages**: Limited training data
- **Indigenous languages** (Navajo, Cherokee, Hmong): Very limited resources
- **Meitei, Hakka**: Scarce linguistic resources

### ❌ Not Yet Implemented
- **Japanese pitch accent**: Complex mora-based system
- **Mayan languages**: Very limited resources
- **Many endangered tonal languages**

## Best Practices for Implementation

### 1. Always Validate Before Detection

```python
if not LanguageConfig.supports_tones(language_code):
    return {"error": "This language does not use tones"}

support_level = LanguageConfig.is_feature_available(
    language_code,
    "tone_detection"
)

if support_level == FeatureSupport.UNAVAILABLE:
    # Don't attempt tone detection
    pass
elif support_level == FeatureSupport.EXPERIMENTAL:
    # Warn user about limited accuracy
    pass
```

### 2. Provide Context-Aware Feedback

Different feedback strategies for:
- **Beginner**: Focus on basic tone distinction
- **Intermediate**: Introduce tone sandhi
- **Advanced**: Complex tonal interactions

### 3. Handle Dialectal Variation

Many tonal languages have significant dialectal differences:
- **Vietnamese**: Northern (6 tones) vs. Southern (5 tones)
- **Chinese**: Mandarin vs. Cantonese vs. Hakka
- **Hmong**: White Hmong vs. Green Hmong

### 4. Combine with Pronunciation Assessment

Tone is just one aspect of pronunciation:
```python
# Get full pronunciation analysis
pron_result = await speech_service.analyze_pronunciation(
    audio_data, reference_text, language
)

# Get specific tone analysis
tone_result = await speech_service.detect_tone(
    audio_data, language, reference_text, expected_tones
)

# Combine both for comprehensive feedback
```

## Future Enhancements

### Planned Features
1. **Japanese pitch accent** support
2. **Korean pitch patterns** (Seoul dialect)
3. **More African languages** (Akan, Wolof, Swahili)
4. **Intonation analysis** for non-tonal languages
5. **Tone sandhi prediction** and teaching
6. **Real-time tone visualization**
7. **Native speaker comparison** library

### Research Areas
- Custom tone detection models for under-resourced languages
- Cross-linguistic tone perception studies
- Adaptive learning algorithms for tone acquisition
- Gamification of tone practice

## References and Resources

### Linguistic Resources
- Chao, Yuen Ren. *A Grammar of Spoken Chinese* (1968)
- Yip, Moira. *Tone* (2002)
- Hyman, Larry M. "In Defense of Prosodic Typology" (2006)

### Azure Speech Documentation
- [Pronunciation Assessment](https://docs.microsoft.com/en-us/azure/cognitive-services/speech-service/how-to-pronunciation-assessment)
- [Language Support](https://docs.microsoft.com/en-us/azure/cognitive-services/speech-service/language-support)

### Implementation Details
- `backend/app/core/language_config.py`: Complete configuration
- `backend/app/services/tone_detection_service.py`: Tone analysis engine
- `backend/app/services/speech_service.py`: Main API interface

---

**Last Updated**: January 6, 2026
**Version**: 1.0.0
**Contributors**: Development Team
