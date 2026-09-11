# Test Audio Fixtures

This directory contains audio samples for automated testing of speech recognition, tone detection, and audio quality analysis features.

## Directory Structure

```
fixtures/audio/
├── mandarin/          # Mandarin Chinese tone samples
├── vietnamese/        # Vietnamese tone samples
├── thai/              # Thai tone samples
├── english/           # English vowel samples
├── quality/           # Audio quality test samples
└── duration/          # Duration and silence test samples
```

## Generating Test Fixtures

Run the generator script to create synthetic test audio:

```bash
cd backend/tests
python generate_test_audio.py
```

Requirements:
```bash
pip install numpy
```

## Sample Categories

### 1. Mandarin Chinese Tones
Minimal pairs for the four Mandarin tones plus neutral tone:

| File | Tone | Contour | Expected Detection |
|------|------|---------|-------------------|
| `ma1_high_level.wav` | Tone 1 | High level (55) | tone: 1, accuracy: >90% |
| `ma2_rising.wav` | Tone 2 | Rising (35) | tone: 2, accuracy: >90% |
| `ma3_falling_rising.wav` | Tone 3 | Falling-rising (214) | tone: 3, accuracy: >85% |
| `ma4_falling.wav` | Tone 4 | Falling (51) | tone: 4, accuracy: >90% |
| `ma0_neutral.wav` | Neutral | Light/short | tone: 0, accuracy: >80% |

**Pitch ranges:**
- Tone 1: ~260 Hz (constant)
- Tone 2: 180 → 260 Hz
- Tone 3: 200 → 140 → 130 → 180 Hz
- Tone 4: 260 → 120 Hz

### 2. Vietnamese Tones
Six Vietnamese tones:

| File | Tone | Contour | Expected Detection |
|------|------|---------|-------------------|
| `ma_ngang_level.wav` | Ngang | Mid level | tone: ngang, accuracy: >90% |
| `ma_huyen_falling.wav` | Huyền | Low falling | tone: huyen, accuracy: >85% |
| `ma_sac_rising.wav` | Sắc | High rising | tone: sac, accuracy: >85% |
| `ma_hoi_dipping.wav` | Hỏi | Mid dipping | tone: hoi, accuracy: >80% |
| `ma_nga_rising_glottalized.wav` | Ngã | High rising broken | tone: nga, accuracy: >75% |
| `ma_nang_falling_glottalized.wav` | Nặng | Low falling broken | tone: nang, accuracy: >75% |

### 3. Thai Tones
Five Thai tones:

| File | Tone | Relative Pitch | Expected Detection |
|------|------|----------------|-------------------|
| `maa_mid.wav` | Mid | 3 | tone: mid, accuracy: >90% |
| `maa_low.wav` | Low | 2 | tone: low, accuracy: >90% |
| `maa_falling.wav` | Falling | 5→2 | tone: falling, accuracy: >85% |
| `maa_high.wav` | High | 5 | tone: high, accuracy: >90% |
| `maa_rising.wav` | Rising | 2→5 | tone: rising, accuracy: >85% |

### 4. English Vowels
Common English vowel sounds:

| File | Vowel | Example Word | Expected Phoneme |
|------|-------|--------------|-----------------|
| `ee_vowel.wav` | /iː/ | beat | IY |
| `ih_vowel.wav` | /ɪ/ | bit | IH |
| `eh_vowel.wav` | /ɛ/ | bet | EH |
| `ae_vowel.wav` | /æ/ | bat | AE |
| `ah_vowel.wav` | /ɑː/ | bot | AA |
| `aw_vowel.wav` | /ɔː/ | bought | AO |
| `uh_vowel.wav` | /ʌ/ | but | AH |
| `oo_vowel.wav` | /uː/ | boot | UW |

### 5. Audio Quality Samples
Test samples for audio quality validation:

| File | Condition | Expected Results |
|------|-----------|-----------------|
| `clean_signal.wav` | Clean, no noise | quality: excellent, SNR: >40dB |
| `noisy_snr30db.wav` | Light noise | quality: good, SNR: 28-32dB |
| `noisy_snr20db.wav` | Moderate noise | quality: fair, SNR: 18-22dB, warning |
| `noisy_snr10db.wav` | Heavy noise | quality: poor, SNR: 8-12dB, error |
| `noisy_snr5db.wav` | Very heavy noise | quality: very poor, SNR: 3-7dB, error |
| `clipped_audio.wav` | Clipping distortion | clipping: >1%, error: "reduce gain" |
| `low_volume.wav` | Too quiet | volume: <-40dB, warning: "speak louder" |
| `silence.wav` | Complete silence | volume: -120dB, error: "no audio" |

### 6. Duration Samples
Test samples with various durations:

| File | Duration | Expected Behavior |
|------|----------|-------------------|
| `very_short_100ms.wav` | 100ms | May be rejected as too short |
| `short_500ms.wav` | 500ms | Acceptable minimum |
| `normal_1s.wav` | 1s | Optimal duration |
| `long_3s.wav` | 3s | Acceptable, may be truncated |
| `with_silence_padding.wav` | 2s (1s speech + 1s silence) | Should detect and remove padding |

## Usage in Tests

### Python (pytest)

```python
import pytest
from pathlib import Path

FIXTURES_DIR = Path(__file__).parent / "fixtures" / "audio"

def test_mandarin_tone1():
    audio_path = FIXTURES_DIR / "mandarin" / "ma1_high_level.wav"
    result = analyze_tone(audio_path, language="zh-CN")

    assert result["detected_tone"] == 1
    assert result["accuracy"] > 0.90
    assert result["confidence"] > 0.85

def test_audio_quality_clean():
    audio_path = FIXTURES_DIR / "quality" / "clean_signal.wav"
    result = analyze_quality(audio_path)

    assert result["overall_quality"] >= 90
    assert result["snr_db"] > 40
    assert len(result["issues"]) == 0
```

### Flutter (Dart)

```dart
test('Mandarin tone 1 detection', () async {
  final audioFile = File('backend/tests/fixtures/audio/mandarin/ma1_high_level.wav');
  final audioData = await audioFile.readAsBytes();

  final result = await toneService.analyzeTone(
    audioData: audioData,
    language: 'zh-CN',
    expectedTones: '1',
  );

  expect(result.syllables[0].detectedTone, equals(1));
  expect(result.syllables[0].accuracy, greaterThan(0.90));
});
```

## Real Audio Samples

For production-grade testing, replace synthetic samples with real human recordings:

### Recording Guidelines
1. **Equipment:** Use quality microphone (min 16kHz, 16-bit)
2. **Environment:** Quiet room, minimal background noise (SNR >30dB)
3. **Format:** WAV, 16kHz, mono, 16-bit PCM
4. **Duration:** 1-3 seconds per sample
5. **Speakers:** Native speakers with clear pronunciation
6. **Naming:** `{language}_{word}_{tone}_{speaker_id}.wav`

### Recommended Real Sample Sets
- **Mandarin:** 20+ minimal pairs from 3+ native speakers
- **Vietnamese:** 30+ tone pairs (6 tones × 5 words) from 3+ speakers
- **Thai:** 25+ tone samples from 3+ speakers
- **English:** 50+ phoneme samples covering all common sounds

### Storage
- Store real recordings in `fixtures/audio/real/`
- Keep synthetic samples in language-specific folders
- Document metadata in `real_samples_manifest.json`

## Expected Test Results Summary

### Tone Detection Accuracy Targets
- **Tier 1 (Easy):** Tone 1, 2, 4 (Mandarin), High/Low (Thai) → >90%
- **Tier 2 (Medium):** Tone 3 (Mandarin), Rising/Falling (Thai) → >85%
- **Tier 3 (Hard):** Glottalized tones (Vietnamese) → >75%

### Audio Quality Acceptance
- **Excellent:** SNR >40dB, no clipping, volume -20 to -10dB
- **Good:** SNR >30dB, <0.1% clipping, volume -30 to -10dB
- **Fair:** SNR >20dB, <1% clipping, volume -40 to -10dB
- **Poor:** SNR <20dB or >1% clipping → Warning/Rejection

### Processing Time Benchmarks
- Speech analysis: <2 seconds
- Tone detection: <1 second
- Quality analysis: <0.5 seconds
- Audio optimization: <1 second

## Continuous Integration

Add to CI pipeline:

```yaml
- name: Generate test audio
  run: |
    cd backend/tests
    python generate_test_audio.py

- name: Run audio tests
  run: pytest backend/tests/test_speech_analysis.py -v

- name: Check test coverage
  run: pytest --cov=app.services.speech_service backend/tests/
```

## Maintenance

- **Monthly:** Regenerate synthetic samples if algorithms change
- **Quarterly:** Add new real recordings from diverse speakers
- **Yearly:** Review and update expected accuracy targets

## Contributing

When adding new test samples:
1. Document expected results in this README
2. Add corresponding test cases
3. Verify with at least 3 runs to establish baseline
4. Update manifest with metadata (speaker, equipment, date)

## References

- Mandarin tone research: Chao (1968), Xu (1997)
- Vietnamese tone research: Brunelle (2009)
- Thai tone research: Abramson (1962)
- Audio quality standards: ITU-T P.862, P.863
