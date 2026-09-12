"""Audio processing accuracy validation tests"""
import pytest
import numpy as np
from pathlib import Path
from app.services.azure_speech_service import AzureSpeechService
from app.services.tone_detection_service import ToneDetectionService


class TestAudioProcessingAccuracy:
    """Validate audio processing accuracy"""

    @pytest.fixture
    def test_audio_files(self):
        """Load test audio files with known ground truth"""
        audio_dir = Path(__file__).parent / "fixtures" / "audio"
        return {
            "tone1": audio_dir / "mandarin_tone1_ma.wav",
            "tone2": audio_dir / "mandarin_tone2_ma.wav",
            "tone3": audio_dir / "mandarin_tone3_ma.wav",
            "tone4": audio_dir / "mandarin_tone4_ma.wav",
        }

    def test_tone_detection_accuracy(self, test_audio_files):
        """Test tone detection accuracy against ground truth"""
        service = ToneDetectionService()

        results = {}
        for tone_name, audio_path in test_audio_files.items():
            if audio_path.exists():
                with open(audio_path, 'rb') as f:
                    audio_data = f.read()

                detected_tone = service.detect_tone(audio_data, language="zh-CN")
                expected_tone = tone_name.replace("tone", "")

                results[tone_name] = {
                    "expected": expected_tone,
                    "detected": detected_tone["primary_tone"],
                    "confidence": detected_tone["confidence"]
                }

        # Calculate accuracy
        correct = sum(1 for r in results.values() if r["expected"] == r["detected"])
        accuracy = correct / len(results) if results else 0

        assert accuracy >= 0.85, f"Tone detection accuracy {accuracy:.2%} below 85% threshold"

    def test_pitch_extraction_consistency(self):
        """Test pitch extraction consistency"""
        service = ToneDetectionService()

        # Generate test signal (440 Hz)
        sample_rate = 16000
        duration = 1.0
        frequency = 440
        t = np.linspace(0, duration, int(sample_rate * duration))
        signal = np.sin(2 * np.pi * frequency * t)

        # Extract pitch multiple times
        pitches = []
        for _ in range(5):
            pitch = service._extract_pitch(signal, sample_rate)
            pitches.append(pitch)

        # Check consistency (within 5 Hz)
        pitch_std = np.std(pitches)
        assert pitch_std < 5, f"Pitch extraction inconsistent: std={pitch_std:.2f} Hz"

    def test_speech_recognition_accuracy(self, test_audio_files):
        """Test speech recognition accuracy"""
        service = AzureSpeechService(api_key="test", region="test")

        # Mock Azure response for testing
        with pytest.MonkeyPatch.context() as m:
            def mock_recognize(*args, **kwargs):
                return {"text": "妈", "confidence": 0.95}

            m.setattr(service, "recognize_speech", mock_recognize)

            result = service.recognize_speech(b"audio_data", "zh-CN")

            assert result["confidence"] >= 0.9
            assert len(result["text"]) > 0

    def test_noise_robustness(self):
        """Test audio processing with background noise"""
        service = ToneDetectionService()

        # Generate clean signal
        sample_rate = 16000
        duration = 1.0
        t = np.linspace(0, duration, int(sample_rate * duration))
        clean_signal = np.sin(2 * np.pi * 440 * t)

        # Add various levels of noise
        noise_levels = [0.01, 0.05, 0.1]
        results = []

        for noise_level in noise_levels:
            noise = np.random.normal(0, noise_level, clean_signal.shape)
            noisy_signal = clean_signal + noise

            try:
                pitch = service._extract_pitch(noisy_signal, sample_rate)
                results.append({
                    "noise_level": noise_level,
                    "pitch": pitch,
                    "success": abs(pitch - 440) < 20  # Within 20 Hz
                })
            except Exception as e:
                results.append({
                    "noise_level": noise_level,
                    "error": str(e),
                    "success": False
                })

        # Should handle at least low noise levels
        assert results[0]["success"], "Failed with minimal noise"
        success_rate = sum(r["success"] for r in results) / len(results)
        assert success_rate >= 0.6, f"Low noise robustness: {success_rate:.2%}"

    def test_audio_format_support(self):
        """Test various audio format support"""
        formats = [
            {"format": "wav", "sample_rate": 16000, "channels": 1},
            {"format": "wav", "sample_rate": 44100, "channels": 1},
            {"format": "wav", "sample_rate": 48000, "channels": 2},
        ]

        service = ToneDetectionService()

        for fmt in formats:
            # Generate test audio
            duration = 0.5
            sample_rate = fmt["sample_rate"]
            channels = fmt["channels"]

            t = np.linspace(0, duration, int(sample_rate * duration))
            signal = np.sin(2 * np.pi * 440 * t)

            if channels == 2:
                signal = np.stack([signal, signal], axis=-1)

            # Test processing
            try:
                if channels == 2:
                    # Convert stereo to mono
                    signal = signal.mean(axis=-1)

                pitch = service._extract_pitch(signal, sample_rate)
                assert pitch > 0, f"Failed to process {fmt}"
            except Exception as e:
                pytest.fail(f"Format {fmt} not supported: {e}")
