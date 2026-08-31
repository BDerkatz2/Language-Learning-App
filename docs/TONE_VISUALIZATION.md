# Real-Time Tone Visualization System

## Overview

The Real-Time Tone Visualization system provides visual feedback for pronunciation practice in tonal languages (Mandarin, Vietnamese, Thai, Cantonese). It uses pitch detection, pattern matching, and real-time streaming to help learners perfect their tones.

## Architecture

### Components

1. **Backend Service** (`tone_analysis_service.py`)
   - Pitch extraction using autocorrelation
   - Tone classification with Dynamic Time Warping (DTW)
   - Real-time feedback generation
   - Support for 22 tone types across 4 languages

2. **API Endpoints** (`tone_visualization.py`)
   - REST endpoints for complete analysis
   - WebSocket for real-time streaming
   - Tone information database with examples

3. **Flutter Services**
   - `tone_analysis_service.dart`: API client with WebSocket support
   - `audio_recording_service.dart`: Audio capture and streaming
   - `tone_visualization_widget.dart`: Custom painters for visualization

4. **Practice Screen** (`tone_practice_screen.dart`)
   - Complete user interface
   - Real-time pitch display
   - Analysis results with feedback

## Quick Start

### Backend Setup

1. **Install dependencies:**
```bash
cd backend
pip install numpy scipy fastapi websockets
```

2. **Start the server:**
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Flutter Setup

1. **Add dependencies to `pubspec.yaml`:**
```yaml
dependencies:
  flutter_sound: ^9.2.13
  permission_handler: ^11.0.0
  path_provider: ^2.1.1
  dio: ^5.3.3
  web_socket_channel: ^2.4.0
```

2. **Configure permissions:**

**Android** (`android/app/src/main/AndroidManifest.xml`):
```xml
<uses-permission android:name="android.permission.RECORD_AUDIO" />
<uses-permission android:name="android.permission.INTERNET" />
```

**iOS** (`ios/Runner/Info.plist`):
```xml
<key>NSMicrophoneUsageDescription</key>
<string>This app needs microphone access for pronunciation practice</string>
```

3. **Import and use:**
```dart
import 'package:your_app/features/speech/screens/tone_practice_screen.dart';

// Navigate to practice screen
Navigator.push(
  context,
  MaterialPageRoute(
    builder: (context) => TonePracticeScreen(
      targetTone: 'flat',
      language: 'mandarin',
      toneDescription: 'High and level tone',
      tonePattern: [5, 5],
    ),
  ),
);
```

## API Reference

### REST Endpoints

#### Analyze Complete Audio
```http
POST /api/v1/tone/visualization/analyze
Content-Type: application/json

{
  "audio_base64": "base64_encoded_wav_data",
  "target_tone": "flat",
  "language": "mandarin",
  "sample_rate": 16000
}
```

**Response:**
```json
{
  "detected_tone": "flat",
  "target_tone": "flat",
  "similarity_score": 0.92,
  "tone_pattern": [5, 5],
  "feedback": "Excellent! Your tone is perfect! 🎉",
  "pitch_contour": {
    "timestamps": [0.0, 0.05, 0.1, ...],
    "frequencies": [220.0, 225.0, 223.0, ...],
    "normalized": [0.88, 0.92, 0.90, ...],
    "confidence": [0.85, 0.90, 0.88, ...]
  },
  "visualization_data": {
    "user_pitch": {
      "timestamps": [...],
      "values": [...],
      "confidence": [...]
    },
    "target_contour": [1.0, 1.0, 1.0],
    "detected_contour": [0.98, 0.99, 0.97],
    "pitch_range": {
      "min_hz": 75.0,
      "max_hz": 500.0
    }
  }
}
```

#### Real-Time Feedback
```http
POST /api/v1/tone/visualization/realtime-feedback
Content-Type: application/json

{
  "audio_chunk_base64": "base64_encoded_chunk",
  "target_tone": "rising",
  "language": "mandarin"
}
```

**Response:**
```json
{
  "status": "good",
  "color": "#90EE90",
  "current_pitch": 245.5,
  "target_pitch": 250.0,
  "message": "Good! Keep it up! 👍",
  "pitch_data": {
    "timestamps": [0.0, 0.01, 0.02],
    "values": [0.65, 0.68, 0.72]
  }
}
```

#### Get Available Tones
```http
GET /api/v1/tone/visualization/tones/mandarin
```

**Response:**
```json
{
  "language": "mandarin",
  "tones": [
    {
      "tone_type": "flat",
      "name": "First Tone (Flat)",
      "description": "High and level tone, steady pitch",
      "chao_pattern": [5, 5],
      "example_words": ["妈 (mā - mother)", "八 (bā - eight)"]
    },
    ...
  ]
}
```

### WebSocket

#### Connect
```
ws://localhost:8000/api/v1/tone/visualization/ws/realtime
```

#### Send Audio Chunks
```json
{
  "audio_chunk_base64": "base64_encoded_chunk",
  "target_tone": "dipping",
  "language": "mandarin"
}
```

#### Receive Feedback
```json
{
  "status": "excellent",
  "color": "#00FF00",
  "current_pitch": 198.5,
  "target_pitch": 200.0,
  "message": "Perfect dipping tone!",
  "pitch_data": {
    "timestamps": [0.0, 0.01, 0.02],
    "values": [0.55, 0.45, 0.75]
  }
}
```

## Supported Languages and Tones

### Mandarin Chinese (5 tones)
- **Flat (First Tone)**: [5, 5] - High and level
- **Rising (Second Tone)**: [3, 5] - Mid to high
- **Dipping (Third Tone)**: [2, 1, 4] - Low dip then rise
- **Falling (Fourth Tone)**: [5, 1] - High to low
- **Neutral (Fifth Tone)**: [3] - Light and short

### Vietnamese (6 tones)
- **Level (Ngang)**: [3, 3]
- **Rising (Sắc)**: [3, 5]
- **Falling (Huyền)**: [3, 1]
- **Question (Hỏi)**: [3, 2, 4]
- **Tumbling (Ngã)**: [3, 5, 1]
- **Heavy (Nặng)**: [2, 1]

### Thai (5 tones)
- **Mid**: [3, 3]
- **Low**: [2, 2]
- **Falling**: [4, 1]
- **High**: [4, 4]
- **Rising**: [2, 4]

### Cantonese (6 tones)
- **High Level**: [5, 5]
- **Mid Rising**: [2, 5]
- **Mid Level**: [3, 3]
- **Low Falling**: [2, 1]
- **Low Rising**: [1, 3]
- **Low Level**: [2, 2]

## Technical Details

### Pitch Detection
- **Algorithm**: Autocorrelation
- **Frame Size**: 50ms (800 samples at 16kHz)
- **Hop Size**: 10ms (160 samples)
- **Frequency Range**: 75-500 Hz
- **Windowing**: Hanning window
- **Confidence Threshold**: 30%

### Tone Classification
- **Algorithm**: Dynamic Time Warping (DTW)
- **Chao Tone Letters**: 5-level system (1=lowest, 5=highest)
- **Similarity Threshold**: 60% for classification
- **Feedback Levels**:
  - 90%+: Excellent
  - 70-89%: Good
  - 50-69%: Okay
  - <50%: Off

### Real-Time Performance
- **Target Latency**: <50ms processing time
- **Chunk Size**: 100ms audio chunks
- **Sample Rate**: 16kHz
- **Bit Depth**: 16-bit PCM
- **Channels**: Mono

### Visualization
- **Update Rate**: 10 fps (100ms updates)
- **Pitch Contour**: Smooth bezier curves
- **Grid**: 5 horizontal levels × 4 vertical divisions
- **Colors**:
  - Green (#00FF00): Excellent
  - Light Green (#90EE90): Good
  - Yellow (#FFFF00): Okay
  - Red (#FF6B6B): Off
  - Blue: Target contour

## Usage Examples

### Basic Tone Practice

```dart
// Navigate to practice screen
Navigator.push(
  context,
  MaterialPageRoute(
    builder: (context) => TonePracticeScreen(
      targetTone: 'rising',
      language: 'mandarin',
    ),
  ),
);
```

### Custom Integration

```dart
// Initialize services
final toneService = ToneAnalysisService(
  baseUrl: 'http://localhost:8000',
);

final audioService = AudioRecordingService();
await audioService.initialize();

// Get tone info
final toneInfo = await toneService.getToneInfo('mandarin', 'flat');

// Record and analyze
await audioService.startRecording();
await Future.delayed(Duration(seconds: 2));
final audioData = await audioService.stopRecording();

final result = await toneService.analyzeTone(
  audioData: audioData,
  targetTone: 'flat',
  language: 'mandarin',
);

print('Similarity: ${result.similarityScore * 100}%');
print('Feedback: ${result.feedback}');
```

### WebSocket Streaming

```dart
// Connect to WebSocket
final feedbackStream = toneService.connectRealtimeStream(
  targetTone: 'dipping',
  language: 'mandarin',
);

// Listen for feedback
feedbackStream.listen((feedback) {
  print('Status: ${feedback.status}');
  print('Current pitch: ${feedback.currentPitch}');
  print('Target pitch: ${feedback.targetPitch}');
});

// Start recording with streaming
final realtimeService = RealtimeToneRecordingService(
  audioService: audioService,
  onAudioChunk: (chunk) {
    toneService.sendAudioChunk(
      audioChunk: chunk,
      targetTone: 'dipping',
      language: 'mandarin',
    );
  },
);

await realtimeService.startRealtimeRecording();

// Stop when done
await realtimeService.stopRealtimeRecording();
toneService.disconnectRealtimeStream();
```

## Troubleshooting

### No Pitch Detected
- Ensure microphone permissions are granted
- Check that audio is being recorded (test with device recorder)
- Verify sample rate is 16kHz
- Try speaking louder or closer to microphone
- Confirm pitch is in 75-500 Hz range

### High Latency
- Switch from REST to WebSocket mode
- Reduce chunk size (< 100ms)
- Check network connection
- Verify backend is running locally or on fast server

### Inaccurate Tone Detection
- Speak clearly and sustain the tone
- Avoid background noise
- Ensure correct target tone is selected
- Practice with example words first
- Check that language is set correctly

### WebSocket Connection Issues
- Verify WebSocket URL (ws:// not http://)
- Check firewall settings
- Ensure backend WebSocket support is enabled
- Try REST mode as fallback

## Performance Optimization

### Backend
- Use NumPy vectorized operations
- Cache tone patterns
- Implement connection pooling
- Add Redis for session management
- Use async/await throughout

### Flutter
- Reuse audio buffers
- Implement object pooling for data classes
- Use compute() for heavy processing
- Cache tone information locally
- Batch UI updates (setState)

### Network
- Use WebSocket for real-time (lower overhead)
- Compress audio data before transmission
- Implement reconnection with exponential backoff
- Add request queuing and deduplication

## Future Enhancements

1. **Multi-syllable Support**: Analyze tone sandhi and combinations
2. **Voice Comparison**: Play native speaker examples
3. **Progress Tracking**: Store and analyze practice history
4. **Adaptive Difficulty**: Adjust thresholds based on skill level
5. **Offline Mode**: On-device pitch detection
6. **Additional Languages**: Korean, Japanese pitch accent
7. **Gamification**: Achievements, streaks, challenges
8. **Social Features**: Compare with other learners

## Contributing

See main project documentation for contribution guidelines.

## License

See main project LICENSE file.
