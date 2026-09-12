/// Service for recording and streaming audio for tone analysis
library;

import 'dart:async';
import 'dart:typed_data';
import 'package:flutter_sound/flutter_sound.dart';
import 'package:permission_handler/permission_handler.dart';
import 'package:path_provider/path_provider.dart';
import 'dart:io';

class AudioRecordingService {
  final FlutterSoundRecorder _recorder = FlutterSoundRecorder();
  final StreamController<Uint8List> _audioChunkController =
      StreamController.broadcast();

  bool _isInitialized = false;
  bool _isRecording = false;
  String? _currentPath;

  Stream<Uint8List> get audioChunkStream => _audioChunkController.stream;
  bool get isRecording => _isRecording;
  bool get isInitialized => _isInitialized;

  /// Initialize the recorder
  Future<void> initialize() async {
    if (_isInitialized) return;

    // Request microphone permission
    final status = await Permission.microphone.request();
    if (!status.isGranted) {
      throw AudioRecordingException('Microphone permission not granted');
    }

    // Open audio session
    await _recorder.openRecorder();
    await _recorder.setSubscriptionDuration(const Duration(milliseconds: 100));

    _isInitialized = true;
  }

  /// Start recording audio
  /// - [streamToServer]: If true, audio chunks are streamed to audioChunkStream
  /// - [chunkDurationMs]: Duration of each audio chunk in milliseconds (for streaming)
  Future<void> startRecording({
    bool streamToServer = false,
    int chunkDurationMs = 100,
  }) async {
    if (!_isInitialized) {
      throw AudioRecordingException('Recorder not initialized');
    }

    if (_isRecording) {
      throw AudioRecordingException('Already recording');
    }

    // Get temp directory for audio file
    final tempDir = await getTemporaryDirectory();
    _currentPath =
        '${tempDir.path}/tone_recording_${DateTime.now().millisecondsSinceEpoch}.wav';

    // Configure codec and sample rate
    await _recorder.startRecorder(
      toFile: _currentPath,
      codec: Codec.pcm16WAV,
      sampleRate: 16000,
      numChannels: 1,
      bitRate: 256000,
    );

    // Set up streaming if requested
    if (streamToServer) {
      _startAudioStream();
    }

    _isRecording = true;
  }

  /// Stop recording and return the complete audio data
  Future<Uint8List> stopRecording() async {
    if (!_isRecording) {
      throw AudioRecordingException('Not currently recording');
    }

    _stopAudioStream();
    await _recorder.stopRecorder();
    _isRecording = false;

    if (_currentPath == null) {
      throw AudioRecordingException('No recording path available');
    }

    // Read the audio file
    final file = File(_currentPath!);
    if (!await file.exists()) {
      throw AudioRecordingException('Recording file not found');
    }

    final audioData = await file.readAsBytes();

    // Clean up temp file
    await file.delete();
    _currentPath = null;

    return audioData;
  }

  /// Pause recording
  Future<void> pauseRecording() async {
    if (!_isRecording) {
      throw AudioRecordingException('Not currently recording');
    }

    await _recorder.pauseRecorder();
  }

  /// Resume recording
  Future<void> resumeRecording() async {
    if (!_isRecording) {
      throw AudioRecordingException('Not currently recording');
    }

    await _recorder.resumeRecorder();
  }

  /// Cancel recording without returning data
  Future<void> cancelRecording() async {
    if (!_isRecording) return;

    await _recorder.stopRecorder();
    _isRecording = false;

    if (_currentPath != null) {
      final file = File(_currentPath!);
      if (await file.exists()) {
        await file.delete();
      }
      _currentPath = null;
    }
  }

  /// Stream audio chunks for real-time processing
  /// This version uses flutter_sound's stream directly
  StreamSubscription? _audioStreamSubscription;

  void _startAudioStream() {
    _audioStreamSubscription = _recorder.onProgress?.listen((event) {
      // flutter_sound provides progress updates
      // We can use this to trigger chunk sending
      // For now, we'll send small chunks based on time
      if (_isRecording) {
        // Signal that audio is being recorded
        // The actual audio data will be retrieved on stop
      }
    });
  }

  void _stopAudioStream() {
    _audioStreamSubscription?.cancel();
    _audioStreamSubscription = null;
  }

  /// Get audio level (for visual feedback)
  Stream<RecordingDisposition> get audioLevelStream {
    return _recorder.onProgress!;
  }

  /// Dispose resources
  Future<void> dispose() async {
    if (_isRecording) {
      await cancelRecording();
    }

    await _audioChunkController.close();

    if (_isInitialized) {
      await _recorder.closeRecorder();
      _isInitialized = false;
    }
  }
}

/// Service for processing audio in real-time with tone analysis
/// Simplified version - records audio and sends complete chunks
class RealtimeToneRecordingService {
  final AudioRecordingService _audioService;
  final Function(Uint8List audioChunk) onAudioChunk;

  Timer? _progressTimer;
  final int _sampleRate;

  RealtimeToneRecordingService({
    required AudioRecordingService audioService,
    required this.onAudioChunk,
    int chunkDurationMs = 100,
    int sampleRate = 16000,
  })  : _audioService = audioService,
        _sampleRate = sampleRate;

  /// Start real-time recording with periodic updates
  Future<void> startRealtimeRecording() async {
    await _audioService.startRecording(streamToServer: false);

    // For now, we'll just record and analyze at the end
    // Real-time streaming requires audio_streams package or similar
    // This will send progress updates to show we're recording
    _progressTimer = Timer.periodic(Duration(milliseconds: 100), (timer) {
      // Just keep the UI updated that we're recording
      // Actual audio will be processed when recording stops
    });
  }

  /// Stop real-time recording
  Future<Uint8List> stopRealtimeRecording() async {
    _progressTimer?.cancel();
    _progressTimer = null;

    return await _audioService.stopRecording();
  }

  /// Cancel real-time recording
  Future<void> cancelRealtimeRecording() async {
    _progressTimer?.cancel();
    _progressTimer = null;

    await _audioService.cancelRecording();
  }

  /// Get current audio level for visual feedback
  Stream<RecordingDisposition> get audioLevelStream =>
      _audioService.audioLevelStream;
}

class AudioRecordingException implements Exception {
  final String message;
  AudioRecordingException(this.message);

  @override
  String toString() => 'AudioRecordingException: $message';
}
