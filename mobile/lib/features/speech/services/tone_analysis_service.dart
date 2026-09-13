/// Service for real-time tone analysis and visualization
library;

import 'dart:async';
import 'dart:convert';
import 'dart:typed_data';
import 'package:dio/dio.dart';
import 'package:web_socket_channel/web_socket_channel.dart';

class ToneAnalysisService {
  final Dio _dio;
  final String baseUrl;
  WebSocketChannel? _wsChannel;
  StreamController<ToneFeedback>? _feedbackController;

  ToneAnalysisService({
    required this.baseUrl,
    Dio? dio,
  }) : _dio = dio ?? Dio();

  /// Analyze complete audio and get tone feedback
  Future<ToneAnalysisResult> analyzeTone({
    required Uint8List audioData,
    required String targetTone,
    String language = 'mandarin',
    int sampleRate = 16000,
  }) async {
    try {
      final base64Audio = base64Encode(audioData);

      final response = await _dio.post(
        '$baseUrl/api/v1/tone/visualization/analyze',
        data: {
          'audio_base64': base64Audio,
          'target_tone': targetTone,
          'language': language,
          'sample_rate': sampleRate,
        },
      );

      return ToneAnalysisResult.fromJson(response.data);
    } catch (e) {
      throw ToneAnalysisException('Failed to analyze tone: $e');
    }
  }

  /// Get quick feedback on audio chunk (REST endpoint)
  Future<ToneFeedback> getRealtimeFeedback({
    required Uint8List audioChunk,
    required String targetTone,
    String language = 'mandarin',
  }) async {
    try {
      final base64Audio = base64Encode(audioChunk);

      final response = await _dio.post(
        '$baseUrl/api/v1/tone/visualization/realtime-feedback',
        data: {
          'audio_chunk_base64': base64Audio,
          'target_tone': targetTone,
          'language': language,
        },
      );

      return ToneFeedback.fromJson(response.data);
    } catch (e) {
      throw ToneAnalysisException('Failed to get realtime feedback: $e');
    }
  }

  /// Connect to WebSocket for continuous real-time feedback
  Stream<ToneFeedback> connectRealtimeStream({
    required String targetTone,
    String language = 'mandarin',
  }) {
    _feedbackController = StreamController<ToneFeedback>.broadcast();

    final wsUrl = baseUrl.replaceFirst('http', 'ws');
    _wsChannel = WebSocketChannel.connect(
      Uri.parse('$wsUrl/api/v1/tone/visualization/ws/realtime'),
    );

    _wsChannel!.stream.listen(
      (message) {
        try {
          final data = jsonDecode(message);
          final feedback = ToneFeedback.fromJson(data);
          _feedbackController!.add(feedback);
        } catch (e) {
          _feedbackController!.addError(e);
        }
      },
      onError: (error) {
        _feedbackController!.addError(error);
      },
      onDone: () {
        _feedbackController!.close();
      },
    );

    return _feedbackController!.stream;
  }

  /// Send audio chunk through WebSocket
  void sendAudioChunk({
    required Uint8List audioChunk,
    required String targetTone,
    String language = 'mandarin',
  }) {
    if (_wsChannel == null) {
      throw ToneAnalysisException('WebSocket not connected');
    }

    final base64Audio = base64Encode(audioChunk);
    _wsChannel!.sink.add(jsonEncode({
      'audio_chunk_base64': base64Audio,
      'target_tone': targetTone,
      'language': language,
    }));
  }

  /// Disconnect WebSocket
  void disconnectRealtimeStream() {
    _wsChannel?.sink.close();
    _wsChannel = null;
    _feedbackController?.close();
    _feedbackController = null;
  }

  /// Get available tones for a language
  Future<List<ToneInfo>> getAvailableTones(String language) async {
    try {
      final response = await _dio.get(
        '$baseUrl/api/v1/tone/visualization/tones/$language',
      );

      final tones = (response.data['tones'] as List)
          .map((json) => ToneInfo.fromJson(json))
          .toList();

      return tones;
    } catch (e) {
      throw ToneAnalysisException('Failed to get available tones: $e');
    }
  }

  /// Get detailed info about a specific tone
  Future<ToneInfo> getToneInfo(String language, String toneType) async {
    try {
      final response = await _dio.get(
        '$baseUrl/api/v1/tone/visualization/tones/$language/$toneType',
      );

      return ToneInfo.fromJson(response.data);
    } catch (e) {
      throw ToneAnalysisException('Failed to get tone info: $e');
    }
  }

  void dispose() {
    disconnectRealtimeStream();
    _dio.close();
  }
}

/// Complete tone analysis result
class ToneAnalysisResult {
  final String? detectedTone;
  final String? targetTone;
  final double similarityScore;
  final List<int> tonePattern;
  final String feedback;
  final PitchContour pitchContour;
  final VisualizationData visualizationData;

  ToneAnalysisResult({
    this.detectedTone,
    this.targetTone,
    required this.similarityScore,
    required this.tonePattern,
    required this.feedback,
    required this.pitchContour,
    required this.visualizationData,
  });

  factory ToneAnalysisResult.fromJson(Map<String, dynamic> json) {
    return ToneAnalysisResult(
      detectedTone: json['detected_tone'],
      targetTone: json['target_tone'],
      similarityScore: json['similarity_score'].toDouble(),
      tonePattern: List<int>.from(json['tone_pattern']),
      feedback: json['feedback'],
      pitchContour: PitchContour.fromJson(json['pitch_contour']),
      visualizationData: VisualizationData.fromJson(json['visualization_data']),
    );
  }
}

/// Pitch contour data
class PitchContour {
  final List<double> timestamps;
  final List<double> frequencies;
  final List<double> normalized;
  final List<double> confidence;

  PitchContour({
    required this.timestamps,
    required this.frequencies,
    required this.normalized,
    required this.confidence,
  });

  factory PitchContour.fromJson(Map<String, dynamic> json) {
    return PitchContour(
      timestamps: List<double>.from(json['timestamps']),
      frequencies: List<double>.from(json['frequencies']),
      normalized: List<double>.from(json['normalized']),
      confidence: List<double>.from(json['confidence']),
    );
  }
}

/// Visualization data with target and detected contours
class VisualizationData {
  final UserPitch userPitch;
  final List<double>? targetContour;
  final List<double>? detectedContour;
  final PitchRange pitchRange;

  VisualizationData({
    required this.userPitch,
    this.targetContour,
    this.detectedContour,
    required this.pitchRange,
  });

  factory VisualizationData.fromJson(Map<String, dynamic> json) {
    return VisualizationData(
      userPitch: UserPitch.fromJson(json['user_pitch']),
      targetContour: json['target_contour'] != null
          ? List<double>.from(json['target_contour'])
          : null,
      detectedContour: json['detected_contour'] != null
          ? List<double>.from(json['detected_contour'])
          : null,
      pitchRange: PitchRange.fromJson(json['pitch_range']),
    );
  }
}

class UserPitch {
  final List<double> timestamps;
  final List<double> values;
  final List<double> confidence;

  UserPitch({
    required this.timestamps,
    required this.values,
    required this.confidence,
  });

  factory UserPitch.fromJson(Map<String, dynamic> json) {
    return UserPitch(
      timestamps: List<double>.from(json['timestamps']),
      values: List<double>.from(json['values']),
      confidence: List<double>.from(json['confidence']),
    );
  }
}

class PitchRange {
  final double minHz;
  final double maxHz;

  PitchRange({required this.minHz, required this.maxHz});

  factory PitchRange.fromJson(Map<String, dynamic> json) {
    return PitchRange(
      minHz: json['min_hz'].toDouble(),
      maxHz: json['max_hz'].toDouble(),
    );
  }
}

/// Real-time feedback
class ToneFeedback {
  final String status; // excellent, good, okay, off, listening, error
  final String? color;
  final double? currentPitch;
  final double? targetPitch;
  final String? message;
  final PitchData? pitchData;

  ToneFeedback({
    required this.status,
    this.color,
    this.currentPitch,
    this.targetPitch,
    this.message,
    this.pitchData,
  });

  factory ToneFeedback.fromJson(Map<String, dynamic> json) {
    return ToneFeedback(
      status: json['status'],
      color: json['color'],
      currentPitch: json['current_pitch']?.toDouble(),
      targetPitch: json['target_pitch']?.toDouble(),
      message: json['message'],
      pitchData: json['pitch_data'] != null
          ? PitchData.fromJson(json['pitch_data'])
          : null,
    );
  }
}

class PitchData {
  final List<double> timestamps;
  final List<double> values;

  PitchData({required this.timestamps, required this.values});

  factory PitchData.fromJson(Map<String, dynamic> json) {
    return PitchData(
      timestamps: List<double>.from(json['timestamps']),
      values: List<double>.from(json['values']),
    );
  }
}

/// Tone information
class ToneInfo {
  final String toneType;
  final String language;
  final String name;
  final String description;
  final List<int> chaoPattern;
  final List<String> exampleWords;
  final String? audioUrl;

  ToneInfo({
    required this.toneType,
    required this.language,
    required this.name,
    required this.description,
    required this.chaoPattern,
    required this.exampleWords,
    this.audioUrl,
  });

  factory ToneInfo.fromJson(Map<String, dynamic> json) {
    return ToneInfo(
      toneType: json['tone_type'],
      language: json['language'],
      name: json['name'],
      description: json['description'],
      chaoPattern: List<int>.from(json['chao_pattern']),
      exampleWords: List<String>.from(json['example_words']),
      audioUrl: json['audio_url'],
    );
  }
}

class ToneAnalysisException implements Exception {
  final String message;
  ToneAnalysisException(this.message);

  @override
  String toString() => 'ToneAnalysisException: $message';
}
