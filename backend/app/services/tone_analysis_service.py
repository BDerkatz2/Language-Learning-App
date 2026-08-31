"""
Tone Analysis Service for Real-Time Pronunciation Feedback
Provides pitch detection, tone classification, and visual feedback data
"""

import numpy as np
import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class ToneType(str, Enum):
    """Tone types for tonal languages"""
    MANDARIN_FLAT = "mandarin_flat"          # Tone 1: High level (55)
    MANDARIN_RISING = "mandarin_rising"      # Tone 2: Rising (35)
    MANDARIN_DIPPING = "mandarin_dipping"    # Tone 3: Low dipping (214)
    MANDARIN_FALLING = "mandarin_falling"    # Tone 4: Falling (51)
    MANDARIN_NEUTRAL = "mandarin_neutral"    # Tone 5: Neutral
    
    VIETNAMESE_LEVEL = "vietnamese_level"     # Ngang (level)
    VIETNAMESE_RISING = "vietnamese_rising"   # Sắc (rising)
    VIETNAMESE_FALLING = "vietnamese_falling" # Huyền (falling)
    VIETNAMESE_DIPPING = "vietnamese_dipping" # Hỏi (dipping-rising)
    VIETNAMESE_HEAVY = "vietnamese_heavy"     # Nặng (heavy falling)
    VIETNAMESE_TUMBLING = "vietnamese_tumbling" # Ngã (tumbling)
    
    THAI_MID = "thai_mid"                    # Mid tone
    THAI_LOW = "thai_low"                    # Low tone
    THAI_FALLING = "thai_falling"            # Falling tone
    THAI_HIGH = "thai_high"                  # High tone
    THAI_RISING = "thai_rising"              # Rising tone
    
    CANTONESE_HIGH_LEVEL = "cantonese_high_level"     # Tone 1
    CANTONESE_HIGH_RISING = "cantonese_high_rising"   # Tone 2
    CANTONESE_MID_LEVEL = "cantonese_mid_level"       # Tone 3
    CANTONESE_LOW_FALLING = "cantonese_low_falling"   # Tone 4
    CANTONESE_LOW_RISING = "cantonese_low_rising"     # Tone 5
    CANTONESE_LOW_LEVEL = "cantonese_low_level"       # Tone 6


@dataclass
class PitchContour:
    """Represents pitch contour data for visualization"""
    timestamps: List[float]      # Time points in seconds
    frequencies: List[float]     # Pitch frequency in Hz
    normalized: List[float]      # Normalized pitch (0-1) for visualization
    confidence: List[float]      # Confidence score for each point


@dataclass
class ToneAnalysis:
    """Complete tone analysis result"""
    detected_tone: Optional[ToneType]
    target_tone: Optional[ToneType]
    similarity_score: float      # 0-100, how close to target
    pitch_contour: PitchContour
    tone_pattern: List[int]      # Chao tone letters (e.g., [5,5] for flat)
    feedback: str                # Human-readable feedback
    visualization_data: Dict     # Data for real-time visualization


class ToneAnalysisService:
    """
    Service for analyzing pitch and tone patterns in speech
    """
    
    def __init__(self):
        self.sample_rate = 16000
        self.frame_length = 0.05  # 50ms frames
        self.hop_length = 0.01    # 10ms hop
        
        # Pitch range for human speech (Hz)
        self.min_pitch = 75.0
        self.max_pitch = 500.0
        
        # Tone pattern definitions (Chao tone letters: 1=lowest, 5=highest)
        self.tone_patterns = {
            # Mandarin Chinese
            ToneType.MANDARIN_FLAT: [5, 5],
            ToneType.MANDARIN_RISING: [3, 5],
            ToneType.MANDARIN_DIPPING: [2, 1, 4],
            ToneType.MANDARIN_FALLING: [5, 1],
            ToneType.MANDARIN_NEUTRAL: [3, 3],
            
            # Vietnamese
            ToneType.VIETNAMESE_LEVEL: [3, 3, 3],
            ToneType.VIETNAMESE_RISING: [2, 4, 5],
            ToneType.VIETNAMESE_FALLING: [4, 2, 1],
            ToneType.VIETNAMESE_DIPPING: [2, 1, 3],
            ToneType.VIETNAMESE_HEAVY: [4, 1],
            ToneType.VIETNAMESE_TUMBLING: [3, 5, 2],
            
            # Thai
            ToneType.THAI_MID: [3, 3],
            ToneType.THAI_LOW: [2, 2],
            ToneType.THAI_FALLING: [4, 1],
            ToneType.THAI_HIGH: [4, 4],
            ToneType.THAI_RISING: [2, 4],
            
            # Cantonese
            ToneType.CANTONESE_HIGH_LEVEL: [5, 5],
            ToneType.CANTONESE_HIGH_RISING: [3, 5],
            ToneType.CANTONESE_MID_LEVEL: [3, 3],
            ToneType.CANTONESE_LOW_FALLING: [2, 1],
            ToneType.CANTONESE_LOW_RISING: [1, 3],
            ToneType.CANTONESE_LOW_LEVEL: [2, 2],
        }
    
    def extract_pitch(self, audio_data: np.ndarray, sample_rate: int = 16000) -> PitchContour:
        """
        Extract pitch contour from audio data using autocorrelation
        
        Args:
            audio_data: Audio samples as numpy array
            sample_rate: Sample rate in Hz
            
        Returns:
            PitchContour object with pitch data
        """
        try:
            frame_length_samples = int(self.frame_length * sample_rate)
            hop_length_samples = int(self.hop_length * sample_rate)
            
            timestamps = []
            frequencies = []
            confidences = []
            
            # Process audio in overlapping frames
            for i in range(0, len(audio_data) - frame_length_samples, hop_length_samples):
                frame = audio_data[i:i + frame_length_samples]
                
                # Apply window function
                window = np.hanning(len(frame))
                windowed_frame = frame * window
                
                # Compute autocorrelation
                pitch, confidence = self._autocorrelation_pitch(
                    windowed_frame, 
                    sample_rate
                )
                
                if pitch is not None:
                    timestamp = i / sample_rate
                    timestamps.append(timestamp)
                    frequencies.append(pitch)
                    confidences.append(confidence)
            
            # Normalize pitch for visualization
            normalized = self._normalize_pitch(frequencies)
            
            return PitchContour(
                timestamps=timestamps,
                frequencies=frequencies,
                normalized=normalized,
                confidence=confidences
            )
            
        except Exception as e:
            logger.error(f"Pitch extraction failed: {e}", exc_info=True)
            raise
    
    def _autocorrelation_pitch(
        self, 
        frame: np.ndarray, 
        sample_rate: int
    ) -> Tuple[Optional[float], float]:
        """
        Estimate pitch using autocorrelation method
        
        Returns:
            Tuple of (pitch_hz, confidence)
        """
        # Compute autocorrelation
        autocorr = np.correlate(frame, frame, mode='full')
        autocorr = autocorr[len(autocorr)//2:]
        
        # Normalize
        if autocorr[0] == 0:
            return None, 0.0
        
        autocorr = autocorr / autocorr[0]
        
        # Find peaks in autocorrelation
        min_lag = int(sample_rate / self.max_pitch)
        max_lag = int(sample_rate / self.min_pitch)
        
        if max_lag >= len(autocorr):
            return None, 0.0
        
        # Find first peak after minimum lag
        search_region = autocorr[min_lag:max_lag]
        if len(search_region) == 0:
            return None, 0.0
        
        peak_lag = np.argmax(search_region) + min_lag
        confidence = autocorr[peak_lag]
        
        # Confidence threshold
        if confidence < 0.3:
            return None, 0.0
        
        # Convert lag to frequency
        pitch = sample_rate / peak_lag
        
        return pitch, float(confidence)
    
    def _normalize_pitch(self, frequencies: List[float]) -> List[float]:
        """
        Normalize pitch values to 0-1 range for visualization
        Uses speaker-relative normalization
        """
        if not frequencies:
            return []
        
        # Use log scale for better perceptual representation
        log_freqs = [np.log2(f) for f in frequencies]
        min_log = min(log_freqs)
        max_log = max(log_freqs)
        
        if max_log == min_log:
            return [0.5] * len(frequencies)
        
        normalized = [(f - min_log) / (max_log - min_log) for f in log_freqs]
        return normalized
    
    def classify_tone(
        self, 
        pitch_contour: PitchContour,
        language: str = "mandarin"
    ) -> Optional[ToneType]:
        """
        Classify tone based on pitch contour
        
        Args:
            pitch_contour: Extracted pitch contour
            language: Target language for tone classification
            
        Returns:
            Detected tone type or None
        """
        if not pitch_contour.frequencies:
            return None
        
        # Convert pitch contour to Chao tone letters
        detected_pattern = self._contour_to_chao(pitch_contour.normalized)
        
        # Find best matching tone for the language
        language_prefix = language.lower()
        best_match = None
        best_similarity = 0.0
        
        for tone_type, pattern in self.tone_patterns.items():
            if tone_type.value.startswith(language_prefix):
                similarity = self._pattern_similarity(detected_pattern, pattern)
                if similarity > best_similarity:
                    best_similarity = similarity
                    best_match = tone_type
        
        # Threshold for classification
        if best_similarity > 0.6:
            return best_match
        
        return None
    
    def _contour_to_chao(self, normalized_pitch: List[float]) -> List[int]:
        """
        Convert normalized pitch contour to Chao tone letters (1-5)
        """
        if not normalized_pitch:
            return []
        
        # Divide contour into key points (beginning, middle, end)
        if len(normalized_pitch) < 3:
            # Too short, use what we have
            return [int(p * 4) + 1 for p in normalized_pitch]
        
        # Sample key points
        indices = [0, len(normalized_pitch) // 2, -1]
        key_points = [normalized_pitch[i] for i in indices]
        
        # Convert to Chao scale (1-5)
        chao_letters = [int(p * 4) + 1 for p in key_points]
        
        return chao_letters
    
    def _pattern_similarity(self, pattern1: List[int], pattern2: List[int]) -> float:
        """
        Calculate similarity between two tone patterns
        Uses dynamic time warping for different lengths
        """
        if not pattern1 or not pattern2:
            return 0.0
        
        # Simple DTW implementation
        len1, len2 = len(pattern1), len(pattern2)
        dtw = np.zeros((len1 + 1, len2 + 1))
        dtw[0, :] = np.inf
        dtw[:, 0] = np.inf
        dtw[0, 0] = 0
        
        for i in range(1, len1 + 1):
            for j in range(1, len2 + 1):
                cost = abs(pattern1[i-1] - pattern2[j-1])
                dtw[i, j] = cost + min(dtw[i-1, j], dtw[i, j-1], dtw[i-1, j-1])
        
        # Normalize by path length
        distance = dtw[len1, len2]
        max_distance = max(len1, len2) * 4  # Max difference on Chao scale
        similarity = 1.0 - (distance / max_distance)
        
        return max(0.0, similarity)
    
    def analyze_tone(
        self,
        audio_data: np.ndarray,
        target_tone: Optional[ToneType] = None,
        language: str = "mandarin",
        sample_rate: int = 16000
    ) -> ToneAnalysis:
        """
        Complete tone analysis with feedback
        
        Args:
            audio_data: Audio samples
            target_tone: Expected tone (for learning scenarios)
            language: Target language
            sample_rate: Audio sample rate
            
        Returns:
            ToneAnalysis object with complete results
        """
        try:
            # Extract pitch contour
            pitch_contour = self.extract_pitch(audio_data, sample_rate)
            
            # Classify detected tone
            detected_tone = self.classify_tone(pitch_contour, language)
            
            # Calculate similarity to target
            similarity_score = 0.0
            if target_tone and detected_tone:
                target_pattern = self.tone_patterns.get(target_tone, [])
                detected_pattern = self._contour_to_chao(pitch_contour.normalized)
                similarity_score = self._pattern_similarity(
                    detected_pattern, 
                    target_pattern
                ) * 100
            
            # Generate feedback
            feedback = self._generate_feedback(
                detected_tone,
                target_tone,
                similarity_score
            )
            
            # Prepare visualization data
            visualization_data = self._prepare_visualization_data(
                pitch_contour,
                detected_tone,
                target_tone
            )
            
            # Get tone pattern for detected tone
            tone_pattern = []
            if detected_tone:
                tone_pattern = self.tone_patterns.get(detected_tone, [])
            
            return ToneAnalysis(
                detected_tone=detected_tone,
                target_tone=target_tone,
                similarity_score=similarity_score,
                pitch_contour=pitch_contour,
                tone_pattern=tone_pattern,
                feedback=feedback,
                visualization_data=visualization_data
            )
            
        except Exception as e:
            logger.error(f"Tone analysis failed: {e}", exc_info=True)
            raise
    
    def _generate_feedback(
        self,
        detected: Optional[ToneType],
        target: Optional[ToneType],
        similarity: float
    ) -> str:
        """Generate human-readable feedback"""
        if not target:
            if detected:
                return f"Detected tone: {detected.value.replace('_', ' ').title()}"
            return "Could not detect tone clearly. Try speaking more clearly."
        
        if not detected:
            return f"Target tone is {target.value.replace('_', ' ').title()}. Try again with clearer pronunciation."
        
        if detected == target:
            if similarity >= 90:
                return "Excellent! Your tone is perfect! 🎉"
            elif similarity >= 75:
                return "Great! Your tone is very close to the target. 👍"
            else:
                return "Good! You got the tone, but try to make it more precise."
        else:
            target_name = target.value.replace('_', ' ').title()
            detected_name = detected.value.replace('_', ' ').title()
            return f"You said {detected_name}, but the target is {target_name}. Try again! 💪"
    
    def _prepare_visualization_data(
        self,
        pitch_contour: PitchContour,
        detected: Optional[ToneType],
        target: Optional[ToneType]
    ) -> Dict:
        """Prepare data for real-time visualization"""
        
        # Target contour for comparison
        target_contour = None
        if target:
            target_pattern = self.tone_patterns.get(target, [])
            target_contour = self._pattern_to_contour(target_pattern)
        
        # Detected contour
        detected_contour = None
        if detected:
            detected_pattern = self.tone_patterns.get(detected, [])
            detected_contour = self._pattern_to_contour(detected_pattern)
        
        return {
            "user_pitch": {
                "timestamps": pitch_contour.timestamps,
                "values": pitch_contour.normalized,
                "confidence": pitch_contour.confidence
            },
            "target_contour": target_contour,
            "detected_contour": detected_contour,
            "pitch_range": {
                "min_hz": self.min_pitch,
                "max_hz": self.max_pitch
            }
        }
    
    def _pattern_to_contour(self, pattern: List[int]) -> List[float]:
        """Convert Chao pattern to smooth contour for visualization"""
        if not pattern:
            return []
        
        # Normalize to 0-1 range
        normalized = [(p - 1) / 4.0 for p in pattern]
        
        # Interpolate for smooth visualization
        if len(normalized) < 10:
            # Add interpolation points
            smooth = []
            for i in range(len(normalized) - 1):
                smooth.append(normalized[i])
                # Add 3 intermediate points
                for j in range(1, 4):
                    t = j / 4.0
                    interp = normalized[i] * (1 - t) + normalized[i + 1] * t
                    smooth.append(interp)
            smooth.append(normalized[-1])
            return smooth
        
        return normalized
    
    def get_real_time_feedback(
        self,
        audio_chunk: np.ndarray,
        target_tone: ToneType,
        language: str = "mandarin"
    ) -> Dict:
        """
        Process audio chunk for real-time feedback
        Optimized for low latency
        
        Returns:
            Dictionary with instant feedback data
        """
        try:
            # Quick pitch detection on small chunk
            pitch_contour = self.extract_pitch(audio_chunk, self.sample_rate)
            
            if not pitch_contour.frequencies:
                return {
                    "status": "listening",
                    "message": "Speak now...",
                    "pitch_data": None
                }
            
            # Get current pitch (last few points)
            recent_pitch = pitch_contour.normalized[-3:] if len(pitch_contour.normalized) >= 3 else pitch_contour.normalized
            
            # Simple real-time comparison
            target_pattern = self.tone_patterns.get(target_tone, [])
            if not target_pattern:
                return {
                    "status": "error",
                    "message": "Unknown target tone"
                }
            
            # Normalize target pattern
            target_normalized = [(p - 1) / 4.0 for p in target_pattern]
            
            # Calculate instant similarity
            if recent_pitch:
                avg_user_pitch = sum(recent_pitch) / len(recent_pitch)
                avg_target_pitch = sum(target_normalized) / len(target_normalized)
                difference = abs(avg_user_pitch - avg_target_pitch)
                
                # Visual feedback
                if difference < 0.1:
                    status = "excellent"
                    color = "#00FF00"  # Green
                elif difference < 0.2:
                    status = "good"
                    color = "#90EE90"  # Light green
                elif difference < 0.3:
                    status = "okay"
                    color = "#FFFF00"  # Yellow
                else:
                    status = "off"
                    color = "#FF6B6B"  # Red
            else:
                status = "listening"
                color = "#808080"  # Gray
            
            return {
                "status": status,
                "color": color,
                "current_pitch": recent_pitch[-1] if recent_pitch else 0.5,
                "target_pitch": target_normalized[len(recent_pitch) - 1] if len(recent_pitch) <= len(target_normalized) else target_normalized[-1],
                "pitch_data": {
                    "timestamps": pitch_contour.timestamps,
                    "values": pitch_contour.normalized
                }
            }
            
        except Exception as e:
            logger.error(f"Real-time feedback failed: {e}", exc_info=True)
            return {
                "status": "error",
                "message": str(e)
            }


# Singleton instance
_tone_service = None

def get_tone_service() -> ToneAnalysisService:
    """Get singleton tone analysis service"""
    global _tone_service
    if _tone_service is None:
        _tone_service = ToneAnalysisService()
    return _tone_service
