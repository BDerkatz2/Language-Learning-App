"""
Generate synthetic test audio files for automated testing
Creates minimal pairs for tone testing and pronunciation analysis
"""

import numpy as np
import wave
import os
from pathlib import Path
from typing import Tuple, List

# Audio parameters
SAMPLE_RATE = 16000  # 16kHz (standard for speech recognition)
DURATION = 1.0  # 1 second per sample
AMPLITUDE = 0.7  # 70% of max amplitude

# Output directory
FIXTURES_DIR = Path(__file__).parent / "fixtures" / "audio"


def generate_sine_wave(
    frequency: float,
    duration: float = DURATION,
    sample_rate: int = SAMPLE_RATE,
    amplitude: float = AMPLITUDE
) -> np.ndarray:
    """Generate a pure sine wave"""
    t = np.linspace(0, duration, int(sample_rate * duration))
    return (amplitude * np.sin(2 * np.pi * frequency * t)).astype(np.float32)


def generate_tone_contour(
    frequencies: List[float],
    duration: float = DURATION,
    sample_rate: int = SAMPLE_RATE,
    amplitude: float = AMPLITUDE
) -> np.ndarray:
    """Generate audio with changing frequency (for tone contours)"""
    samples = int(sample_rate * duration)
    t = np.linspace(0, duration, samples)

    # Interpolate frequencies over time
    freq_points = np.linspace(0, samples - 1, len(frequencies))
    freq_interp = np.interp(np.arange(samples), freq_points, frequencies)

    # Generate signal with varying frequency
    phase = 2 * np.pi * np.cumsum(freq_interp) / sample_rate
    return (amplitude * np.sin(phase)).astype(np.float32)


def add_noise(
    signal: np.ndarray,
    snr_db: float = 20.0
) -> np.ndarray:
    """Add white noise to signal at specified SNR"""
    signal_power = np.mean(signal ** 2)
    noise_power = signal_power / (10 ** (snr_db / 10))
    noise = np.random.normal(0, np.sqrt(noise_power), signal.shape)
    return signal + noise


def save_wav(
    filename: str,
    audio: np.ndarray,
    sample_rate: int = SAMPLE_RATE
):
    """Save audio data as WAV file"""
    # Convert float32 to int16
    audio_int16 = (audio * 32767).astype(np.int16)

    filepath = FIXTURES_DIR / filename
    filepath.parent.mkdir(parents=True, exist_ok=True)

    with wave.open(str(filepath), 'w') as wav_file:
        wav_file.setnchannels(1)  # Mono
        wav_file.setsampwidth(2)  # 16-bit
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(audio_int16.tobytes())

    print(f"Created: {filepath}")


def generate_mandarin_tones():
    """Generate Mandarin Chinese tone minimal pairs (ma1, ma2, ma3, ma4)"""
    print("\n=== Generating Mandarin Tones ===")

    base_freq = 200  # Base frequency (Hz)

    # Tone 1: High level (55)
    tone1 = generate_tone_contour([base_freq * 1.3] * 5, duration=0.5)
    save_wav("mandarin/ma1_high_level.wav", tone1)

    # Tone 2: Rising (35)
    tone2 = generate_tone_contour([base_freq * 0.9, base_freq * 1.3], duration=0.5)
    save_wav("mandarin/ma2_rising.wav", tone2)

    # Tone 3: Falling-rising (214)
    tone3 = generate_tone_contour([
        base_freq * 1.0,
        base_freq * 0.7,
        base_freq * 0.65,
        base_freq * 0.9
    ], duration=0.6)
    save_wav("mandarin/ma3_falling_rising.wav", tone3)

    # Tone 4: Falling (51)
    tone4 = generate_tone_contour([base_freq * 1.3, base_freq * 0.6], duration=0.4)
    save_wav("mandarin/ma4_falling.wav", tone4)

    # Neutral tone
    neutral = generate_tone_contour([base_freq * 0.9] * 3, duration=0.3)
    save_wav("mandarin/ma0_neutral.wav", neutral)


def generate_vietnamese_tones():
    """Generate Vietnamese tone minimal pairs"""
    print("\n=== Generating Vietnamese Tones ===")

    base_freq = 180

    # Ngang (level)
    ngang = generate_tone_contour([base_freq] * 5, duration=0.5)
    save_wav("vietnamese/ma_ngang_level.wav", ngang)

    # Huyền (falling)
    huyen = generate_tone_contour([base_freq * 1.1, base_freq * 0.7], duration=0.5)
    save_wav("vietnamese/ma_huyen_falling.wav", huyen)

    # Sắc (rising)
    sac = generate_tone_contour([base_freq * 0.8, base_freq * 1.3], duration=0.4)
    save_wav("vietnamese/ma_sac_rising.wav", sac)

    # Hỏi (dipping)
    hoi = generate_tone_contour([
        base_freq,
        base_freq * 0.85,
        base_freq * 1.1
    ], duration=0.5)
    save_wav("vietnamese/ma_hoi_dipping.wav", hoi)

    # Ngã (rising glottalized)
    nga = generate_tone_contour([base_freq * 0.9, base_freq * 1.4], duration=0.3)
    save_wav("vietnamese/ma_nga_rising_glottalized.wav", nga)

    # Nặng (falling glottalized)
    nang = generate_tone_contour([base_freq * 1.0, base_freq * 0.5], duration=0.3)
    save_wav("vietnamese/ma_nang_falling_glottalized.wav", nang)


def generate_thai_tones():
    """Generate Thai tone minimal pairs"""
    print("\n=== Generating Thai Tones ===")

    base_freq = 200

    # Mid tone
    mid = generate_tone_contour([base_freq] * 5, duration=0.5)
    save_wav("thai/maa_mid.wav", mid)

    # Low tone
    low = generate_tone_contour([base_freq * 0.75] * 5, duration=0.5)
    save_wav("thai/maa_low.wav", low)

    # Falling tone
    falling = generate_tone_contour([base_freq * 1.2, base_freq * 0.7], duration=0.5)
    save_wav("thai/maa_falling.wav", falling)

    # High tone
    high = generate_tone_contour([base_freq * 1.3] * 5, duration=0.5)
    save_wav("thai/maa_high.wav", high)

    # Rising tone
    rising = generate_tone_contour([base_freq * 0.8, base_freq * 1.3], duration=0.5)
    save_wav("thai/maa_rising.wav", rising)


def generate_english_vowels():
    """Generate English vowel sounds"""
    print("\n=== Generating English Vowels ===")

    # Simple vowel formants (simplified)
    vowels = {
        "ee": (270, 2290),  # beat
        "ih": (390, 1990),  # bit
        "eh": (530, 1840),  # bet
        "ae": (660, 1720),  # bat
        "ah": (730, 1090),  # bot
        "aw": (570, 840),   # bought
        "uh": (440, 1020),  # but
        "oo": (300, 870),   # boot
    }

    for vowel, (f1, f2) in vowels.items():
        # Generate two formants
        signal1 = generate_sine_wave(f1, duration=0.5, amplitude=0.4)
        signal2 = generate_sine_wave(f2, duration=0.5, amplitude=0.3)
        combined = signal1 + signal2

        save_wav(f"english/{vowel}_vowel.wav", combined)


def generate_noise_samples():
    """Generate samples with various noise levels"""
    print("\n=== Generating Noise Test Samples ===")

    # Clean signal
    clean = generate_sine_wave(440, duration=1.0)  # A440
    save_wav("quality/clean_signal.wav", clean)

    # Various SNR levels
    for snr in [30, 20, 10, 5]:
        noisy = add_noise(clean.copy(), snr_db=snr)
        save_wav(f"quality/noisy_snr{snr}db.wav", noisy)

    # Clipped audio
    clipped = generate_sine_wave(440, duration=1.0, amplitude=1.5)
    clipped = np.clip(clipped, -1.0, 1.0)
    save_wav("quality/clipped_audio.wav", clipped)

    # Low volume
    quiet = generate_sine_wave(440, duration=1.0, amplitude=0.1)
    save_wav("quality/low_volume.wav", quiet)

    # Silence
    silence = np.zeros(SAMPLE_RATE)
    save_wav("quality/silence.wav", silence)


def generate_duration_samples():
    """Generate samples of various durations"""
    print("\n=== Generating Duration Test Samples ===")

    freq = 440

    # Very short (100ms)
    short = generate_sine_wave(freq, duration=0.1)
    save_wav("duration/very_short_100ms.wav", short)

    # Short (500ms)
    medium_short = generate_sine_wave(freq, duration=0.5)
    save_wav("duration/short_500ms.wav", medium_short)

    # Normal (1s)
    normal = generate_sine_wave(freq, duration=1.0)
    save_wav("duration/normal_1s.wav", normal)

    # Long (3s)
    long = generate_sine_wave(freq, duration=3.0)
    save_wav("duration/long_3s.wav", long)

    # With silence at start and end
    with_silence = np.concatenate([
        np.zeros(int(SAMPLE_RATE * 0.5)),  # 500ms silence
        generate_sine_wave(freq, duration=1.0),
        np.zeros(int(SAMPLE_RATE * 0.5))   # 500ms silence
    ])
    save_wav("duration/with_silence_padding.wav", with_silence)


def main():
    """Generate all test audio fixtures"""
    print("Generating Test Audio Fixtures")
    print("=" * 50)

    # Create output directory
    FIXTURES_DIR.mkdir(parents=True, exist_ok=True)

    # Generate all test samples
    generate_mandarin_tones()
    generate_vietnamese_tones()
    generate_thai_tones()
    generate_english_vowels()
    generate_noise_samples()
    generate_duration_samples()

    print("\n" + "=" * 50)
    print(f"✓ All test fixtures generated in: {FIXTURES_DIR}")
    print("\nNote: These are synthetic audio samples for automated testing.")
    print("For production testing, use real human speech recordings.")


if __name__ == "__main__":
    main()
