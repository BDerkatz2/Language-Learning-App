/// Complete tone practice screen with real-time visualization
library;

import 'package:flutter/material.dart';
import 'dart:async';
import 'dart:typed_data';
import '../services/tone_analysis_service.dart';
import '../services/audio_recording_service.dart';
import '../widgets/tone_visualization_widget.dart';

class TonePracticeScreen extends StatefulWidget {
  final String targetTone;
  final String language;
  final String? toneDescription;
  final List<int>? tonePattern;

  const TonePracticeScreen({
    super.key,
    required this.targetTone,
    this.language = 'mandarin',
    this.toneDescription,
    this.tonePattern,
  });

  @override
  State<TonePracticeScreen> createState() => _TonePracticeScreenState();
}

class _TonePracticeScreenState extends State<TonePracticeScreen> {
  late ToneAnalysisService _toneService;
  late AudioRecordingService _audioService;
  late RealtimeToneRecordingService _realtimeService;

  StreamSubscription<ToneFeedback>? _feedbackSubscription;

  bool _isRecording = false;
  bool _isAnalyzing = false;
  bool _useWebSocket = false; // Disabled for now, use REST API

  ToneFeedback? _currentFeedback;
  ToneAnalysisResult? _analysisResult;
  ToneInfo? _toneInfo;

  String _status = 'Press microphone to start';
  Color _statusColor = Colors.grey;

  double? _currentPitch;
  double? _targetPitch;
  List<double> _pitchHistory = [];
  List<double> _timestampHistory = [];
  List<double>? _targetContour;

  @override
  void initState() {
    super.initState();
    _initializeServices();
    _loadToneInfo();
  }

  Future<void> _initializeServices() async {
    try {
      // Initialize services
      _toneService = ToneAnalysisService(
        baseUrl: 'http://10.0.2.2:8000', // Android emulator localhost
      );

      _audioService = AudioRecordingService();
      await _audioService.initialize();

      _realtimeService = RealtimeToneRecordingService(
        audioService: _audioService,
        onAudioChunk: _onAudioChunk,
        chunkDurationMs: 100,
      );

      setState(() {
        _status = 'Ready! Press microphone to start';
      });
    } catch (e) {
      debugPrint('Error initializing services: $e');
      setState(() {
        _status = 'Initialization error: $e';
        _statusColor = Colors.red;
      });
    }
  }

  Future<void> _loadToneInfo() async {
    try {
      final toneInfo = await _toneService.getToneInfo(
        widget.language,
        widget.targetTone,
      );

      setState(() {
        _toneInfo = toneInfo;
        // Convert Chao pattern to normalized target contour
        _targetContour =
            toneInfo.chaoPattern.map((level) => level / 5.0).toList();
      });
    } catch (e) {
      debugPrint('Error loading tone info: $e');
    }
  }

  void _onAudioChunk(Uint8List audioChunk) {
    if (_useWebSocket) {
      // Send through WebSocket for real-time feedback
      _toneService.sendAudioChunk(
        audioChunk: audioChunk,
        targetTone: widget.targetTone,
        language: widget.language,
      );
    } else {
      // Use REST API for feedback (higher latency but more reliable)
      _toneService
          .getRealtimeFeedback(
        audioChunk: audioChunk,
        targetTone: widget.targetTone,
        language: widget.language,
      )
          .then((feedback) {
        _updateFeedback(feedback);
      }).catchError((error) {
        debugPrint('Error getting feedback: $error');
      });
    }
  }

  void _updateFeedback(ToneFeedback feedback) {
    setState(() {
      _currentFeedback = feedback;
      _status = feedback.message ?? _getStatusMessage(feedback.status);
      _statusColor = _getStatusColor(feedback.status, feedback.color);

      if (feedback.currentPitch != null) {
        _currentPitch = feedback.currentPitch;
        _pitchHistory.add(feedback.currentPitch!);
        _timestampHistory.add(DateTime.now().millisecondsSinceEpoch / 1000.0);

        // Keep only last 3 seconds of data
        if (_timestampHistory.length > 30) {
          _pitchHistory.removeAt(0);
          _timestampHistory.removeAt(0);
        }
      }

      if (feedback.targetPitch != null) {
        _targetPitch = feedback.targetPitch;
      }
    });
  }

  String _getStatusMessage(String status) {
    switch (status) {
      case 'excellent':
        return 'Excellent! Perfect tone! 🎉';
      case 'good':
        return 'Good! Keep it up! 👍';
      case 'okay':
        return 'Getting there... Keep practicing!';
      case 'off':
        return 'Try to match the target tone';
      case 'listening':
        return 'Listening...';
      case 'error':
        return 'Unable to detect pitch';
      default:
        return 'Recording...';
    }
  }

  Color _getStatusColor(String status, String? colorHex) {
    if (colorHex != null) {
      try {
        return Color(int.parse(colorHex.replaceFirst('#', '0xFF')));
      } catch (e) {
        // Fall through to default colors
      }
    }

    switch (status) {
      case 'excellent':
        return Colors.green;
      case 'good':
        return Colors.lightGreen;
      case 'okay':
        return Colors.yellow;
      case 'off':
        return Colors.red;
      case 'listening':
        return Colors.blue;
      case 'error':
        return Colors.grey;
      default:
        return Colors.grey;
    }
  }

  Future<void> _startRecording() async {
    try {
      setState(() {
        _isRecording = true;
        _status = 'Listening...';
        _statusColor = Colors.blue;
        _pitchHistory.clear();
        _timestampHistory.clear();
        _analysisResult = null;
      });

      if (_useWebSocket) {
        // Connect WebSocket
        _feedbackSubscription = _toneService
            .connectRealtimeStream(
          targetTone: widget.targetTone,
          language: widget.language,
        )
            .listen(
          _updateFeedback,
          onError: (error) {
            debugPrint('WebSocket error: $error');
            _showError('Connection error: $error');
          },
        );
      }

      // Start recording
      await _realtimeService.startRealtimeRecording();
    } catch (e) {
      _showError('Failed to start recording: $e');
      setState(() {
        _isRecording = false;
      });
    }
  }

  Future<void> _stopRecording() async {
    try {
      setState(() {
        _isRecording = false;
        _isAnalyzing = true;
        _status = 'Analyzing...';
        _statusColor = Colors.orange;
      });

      // Stop recording and get complete audio
      final audioData = await _realtimeService.stopRealtimeRecording();

      if (_useWebSocket) {
        _toneService.disconnectRealtimeStream();
        await _feedbackSubscription?.cancel();
        _feedbackSubscription = null;
      }

      // Get complete analysis
      final result = await _toneService.analyzeTone(
        audioData: audioData,
        targetTone: widget.targetTone,
        language: widget.language,
      );

      setState(() {
        _analysisResult = result;
        _isAnalyzing = false;
        _status = result.feedback;
        _statusColor = result.similarityScore >= 0.9
            ? Colors.green
            : result.similarityScore >= 0.7
                ? Colors.lightGreen
                : result.similarityScore >= 0.5
                    ? Colors.yellow
                    : Colors.red;

        // Update visualization with complete data
        _pitchHistory = result.pitchContour.normalized;
        _timestampHistory = result.pitchContour.timestamps;

        if (result.visualizationData.targetContour != null) {
          _targetContour = result.visualizationData.targetContour;
        }
      });

      _showAnalysisResults(result);
    } catch (e) {
      _showError('Failed to analyze recording: $e');
      setState(() {
        _isAnalyzing = false;
      });
    }
  }

  void _showAnalysisResults(ToneAnalysisResult result) {
    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      builder: (context) => DraggableScrollableSheet(
        initialChildSize: 0.6,
        minChildSize: 0.4,
        maxChildSize: 0.9,
        expand: false,
        builder: (context, scrollController) => Container(
          padding: const EdgeInsets.all(24),
          child: ListView(
            controller: scrollController,
            children: [
              Text(
                'Analysis Results',
                style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                      fontWeight: FontWeight.bold,
                    ),
              ),
              const SizedBox(height: 24),

              // Score
              _buildScoreCard(result.similarityScore),
              const SizedBox(height: 16),

              // Detected vs Target
              _buildComparisonCard(result),
              const SizedBox(height: 16),

              // Feedback
              Container(
                padding: const EdgeInsets.all(16),
                decoration: BoxDecoration(
                  color: Colors.blue.shade50,
                  borderRadius: BorderRadius.circular(12),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'Feedback',
                      style: Theme.of(context).textTheme.titleMedium?.copyWith(
                            fontWeight: FontWeight.bold,
                          ),
                    ),
                    const SizedBox(height: 8),
                    Text(result.feedback),
                  ],
                ),
              ),
              const SizedBox(height: 24),

              // Action buttons
              Row(
                children: [
                  Expanded(
                    child: OutlinedButton(
                      onPressed: () => Navigator.pop(context),
                      child: const Text('Close'),
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: ElevatedButton(
                      onPressed: () {
                        Navigator.pop(context);
                        _startRecording();
                      },
                      child: const Text('Try Again'),
                    ),
                  ),
                ],
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildScoreCard(double score) {
    final percentage = (score * 100).toInt();
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        gradient: LinearGradient(
          colors: score >= 0.9
              ? [Colors.green.shade400, Colors.green.shade600]
              : score >= 0.7
                  ? [Colors.lightGreen.shade400, Colors.lightGreen.shade600]
                  : score >= 0.5
                      ? [Colors.yellow.shade600, Colors.orange.shade600]
                      : [Colors.red.shade400, Colors.red.shade600],
        ),
        borderRadius: BorderRadius.circular(16),
      ),
      child: Column(
        children: [
          Text(
            '$percentage%',
            style: const TextStyle(
              fontSize: 48,
              fontWeight: FontWeight.bold,
              color: Colors.white,
            ),
          ),
          const SizedBox(height: 8),
          Text(
            score >= 0.9
                ? 'Excellent!'
                : score >= 0.7
                    ? 'Good!'
                    : score >= 0.5
                        ? 'Keep Practicing'
                        : 'Needs Improvement',
            style: const TextStyle(
              fontSize: 20,
              color: Colors.white,
              fontWeight: FontWeight.w500,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildComparisonCard(ToneAnalysisResult result) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.grey.shade100,
        borderRadius: BorderRadius.circular(12),
      ),
      child: Row(
        children: [
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'Target Tone',
                  style: TextStyle(
                    color: Colors.grey.shade600,
                    fontSize: 12,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  result.targetTone ?? widget.targetTone,
                  style: const TextStyle(
                    fontSize: 18,
                    fontWeight: FontWeight.bold,
                  ),
                ),
                const SizedBox(height: 8),
                Text(
                  'Pattern: ${result.tonePattern.join(', ')}',
                  style: TextStyle(
                    color: Colors.grey.shade600,
                    fontSize: 12,
                  ),
                ),
              ],
            ),
          ),
          Container(
            width: 2,
            height: 60,
            color: Colors.grey.shade300,
          ),
          const SizedBox(width: 16),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'Your Tone',
                  style: TextStyle(
                    color: Colors.grey.shade600,
                    fontSize: 12,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  result.detectedTone ?? 'Unknown',
                  style: const TextStyle(
                    fontSize: 18,
                    fontWeight: FontWeight.bold,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  void _showError(String message) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(message),
        backgroundColor: Colors.red,
      ),
    );
  }

  @override
  void dispose() {
    _feedbackSubscription?.cancel();
    _toneService.dispose();
    _audioService.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('Practice: ${widget.targetTone}'),
        actions: [
          // Toggle WebSocket/REST
          IconButton(
            icon: Icon(_useWebSocket ? Icons.wifi : Icons.wifi_off),
            onPressed: () {
              setState(() {
                _useWebSocket = !_useWebSocket;
              });
              ScaffoldMessenger.of(context).showSnackBar(
                SnackBar(
                  content: Text(
                    _useWebSocket
                        ? 'Switched to WebSocket (real-time)'
                        : 'Switched to REST (reliable)',
                  ),
                  duration: const Duration(seconds: 2),
                ),
              );
            },
          ),
        ],
      ),
      body: SafeArea(
        child: Column(
          children: [
            // Tone info card
            if (_toneInfo != null)
              Container(
                margin: const EdgeInsets.all(16),
                padding: const EdgeInsets.all(16),
                decoration: BoxDecoration(
                  color: Colors.blue.shade50,
                  borderRadius: BorderRadius.circular(12),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      _toneInfo!.name,
                      style: const TextStyle(
                        fontSize: 20,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                    const SizedBox(height: 8),
                    Text(_toneInfo!.description),
                    const SizedBox(height: 12),
                    Wrap(
                      spacing: 8,
                      children: _toneInfo!.exampleWords
                          .map((word) => Chip(
                                label: Text(word),
                                backgroundColor: Colors.white,
                              ))
                          .toList(),
                    ),
                  ],
                ),
              ),

            // Visualization
            Expanded(
              child: Center(
                child: ToneVisualizationWidget(
                  status: _currentFeedback?.status ?? 'listening',
                  statusColor: _statusColor,
                  currentPitch: _currentPitch,
                  targetPitch: _targetPitch,
                  pitchHistory: _pitchHistory,
                  targetContour: _targetContour,
                  tonePattern: _toneInfo?.chaoPattern ?? widget.tonePattern,
                  isRecording: _isRecording,
                ),
              ),
            ),

            // Status message
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 16),
              child: Text(
                _status,
                style: TextStyle(
                  fontSize: 16,
                  fontWeight: FontWeight.w500,
                  color: _statusColor,
                ),
                textAlign: TextAlign.center,
              ),
            ),

            // Recording button
            Container(
              padding: const EdgeInsets.all(24),
              child: GestureDetector(
                onTapDown: (_) => _startRecording(),
                onTapUp: (_) => _stopRecording(),
                onTapCancel: () async {
                  if (_isRecording) {
                    await _realtimeService.cancelRealtimeRecording();
                    if (_useWebSocket) {
                      _toneService.disconnectRealtimeStream();
                      await _feedbackSubscription?.cancel();
                    }
                    setState(() {
                      _isRecording = false;
                      _status = 'Press microphone to start';
                      _statusColor = Colors.grey;
                    });
                  }
                },
                child: Container(
                  width: 80,
                  height: 80,
                  decoration: BoxDecoration(
                    color: _isRecording
                        ? Colors.red
                        : _isAnalyzing
                            ? Colors.orange
                            : Theme.of(context).primaryColor,
                    shape: BoxShape.circle,
                    boxShadow: [
                      BoxShadow(
                        color: (_isRecording
                                ? Colors.red
                                : Theme.of(context).primaryColor)
                            .withOpacity(0.3),
                        blurRadius: 20,
                        spreadRadius: _isRecording ? 5 : 0,
                      ),
                    ],
                  ),
                  child: Icon(
                    _isRecording
                        ? Icons.mic
                        : _isAnalyzing
                            ? Icons.hourglass_empty
                            : Icons.mic_none,
                    size: 36,
                    color: Colors.white,
                  ),
                ),
              ),
            ),

            // Instructions
            Padding(
              padding: const EdgeInsets.only(bottom: 24),
              child: Text(
                _isRecording
                    ? 'Release to stop'
                    : _isAnalyzing
                        ? 'Analyzing your tone...'
                        : 'Hold to record',
                style: TextStyle(
                  color: Colors.grey.shade600,
                  fontSize: 14,
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
