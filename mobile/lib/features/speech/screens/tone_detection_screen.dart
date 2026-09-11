import 'package:flutter/material.dart';
import 'package:flutter_sound/flutter_sound.dart';
import 'package:permission_handler/permission_handler.dart';
import 'dart:async';
import 'dart:io';
import 'package:path_provider/path_provider.dart';
import '../widgets/waveform_visualizer.dart';
import '../widgets/tone_feedback_display.dart';
import '../services/tone_analysis_service.dart';
import '../../../core/config/app_config.dart';

class ToneDetectionScreen extends StatefulWidget {
  final String targetPhrase;
  final String language;
  final bool practiceMode;

  const ToneDetectionScreen({
    Key? key,
    required this.targetPhrase,
    required this.language,
    this.practiceMode = false,
  }) : super(key: key);

  @override
  State<ToneDetectionScreen> createState() => _ToneDetectionScreenState();
}

class _ToneDetectionScreenState extends State<ToneDetectionScreen> {
  final FlutterSoundRecorder _recorder = FlutterSoundRecorder();
  final ToneAnalysisService _toneService = ToneAnalysisService(
    baseUrl: AppConfig.apiBaseUrl,
  );

  bool _isRecording = false;
  bool _isProcessing = false;
  bool _recorderInitialized = false;
  String? _recordingPath;
  List<double> _waveformData = [];
  Map<String, dynamic>? _toneAnalysis;
  Timer? _waveformTimer;
  int _attemptCount = 0;
  List<Map<String, dynamic>> _attemptHistory = [];

  @override
  void initState() {
    super.initState();
    _initializeRecorder();
  }

  @override
  void dispose() {
    _waveformTimer?.cancel();
    _recorder.closeRecorder();
    super.dispose();
  }

  Future<void> _initializeRecorder() async {
    final status = await Permission.microphone.request();
    if (status != PermissionStatus.granted) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Microphone permission required')),
      );
      return;
    }

    await _recorder.openRecorder();
    setState(() => _recorderInitialized = true);
  }

  Future<void> _startRecording() async {
    if (!_recorderInitialized) return;

    try {
      final dir = await getTemporaryDirectory();
      _recordingPath =
          '${dir.path}/tone_recording_${DateTime.now().millisecondsSinceEpoch}.wav';

      await _recorder.startRecorder(
        toFile: _recordingPath,
        codec: Codec.pcm16WAV,
      );

      setState(() {
        _isRecording = true;
        _waveformData = [];
        _toneAnalysis = null;
      });

      _startWaveformMonitoring();
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Recording error: $e')),
      );
    }
  }

  void _startWaveformMonitoring() {
    _waveformTimer = Timer.periodic(const Duration(milliseconds: 50), (timer) {
      if (_isRecording && mounted) {
        // Simulate waveform data - FlutterSound doesn't provide real-time amplitude
        // In production, use a proper audio analyzer package
        final amplitude = -20.0 + (DateTime.now().millisecond % 40);
        setState(() {
          _waveformData.add(amplitude);
          if (_waveformData.length > 100) {
            _waveformData.removeAt(0);
          }
        });
      }
    });
  }

  Future<void> _stopRecording() async {
    _waveformTimer?.cancel();
    await _recorder.stopRecorder();

    setState(() {
      _isRecording = false;
      _isProcessing = true;
    });

    await _analyzeRecording();
  }

  Future<void> _analyzeRecording() async {
    if (_recordingPath == null) return;

    try {
      final file = File(_recordingPath!);
      final audioBytes = await file.readAsBytes();

      final result = await _toneService.analyzeTone(
        audioData: audioBytes,
        targetTone: widget.targetPhrase,
        language: widget.language,
      );

      // Convert ToneAnalysisResult to Map for consistency
      final frequencies = result.pitchContour.frequencies;
      final avgPitch = frequencies.isNotEmpty
          ? frequencies.reduce((a, b) => a + b) / frequencies.length
          : 0.0;
      final minPitch = frequencies.isNotEmpty
          ? frequencies.reduce((a, b) => a < b ? a : b)
          : 0.0;
      final maxPitch = frequencies.isNotEmpty
          ? frequencies.reduce((a, b) => a > b ? a : b)
          : 0.0;

      final analysis = {
        'overall_score': result.similarityScore,
        'tone_matches': [], // Can be populated from result data
        'pitch_analysis': {
          'average_pitch': avgPitch,
          'min_pitch': minPitch,
          'max_pitch': maxPitch,
          'pitch_range': maxPitch - minPitch,
        },
        'suggestions': [result.feedback],
        'detected_tone': result.detectedTone,
        'target_tone': result.targetTone,
      };

      setState(() {
        _toneAnalysis = analysis;
        _isProcessing = false;
        _attemptCount++;
        _attemptHistory.add({
          'attempt': _attemptCount,
          'timestamp': DateTime.now(),
          'score': analysis['overall_score'] ?? 0,
          'analysis': analysis,
        });
      });
    } catch (e) {
      setState(() => _isProcessing = false);
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Analysis error: $e')),
      );
    }
  }

  void _retryRecording() {
    setState(() {
      _toneAnalysis = null;
      _waveformData = [];
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(widget.practiceMode ? 'Tone Practice' : 'Tone Detection'),
        actions: [
          IconButton(
            icon: const Icon(Icons.history),
            onPressed: () => _showAttemptHistory(context),
          ),
        ],
      ),
      body: SafeArea(
        child: Column(
          children: [
            Expanded(
              child: SingleChildScrollView(
                padding: const EdgeInsets.all(16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    _buildTargetPhraseCard(),
                    const SizedBox(height: 24),
                    if (widget.practiceMode) _buildHintsCard(),
                    const SizedBox(height: 24),
                    _buildWaveformCard(),
                    const SizedBox(height: 24),
                    if (_toneAnalysis != null) _buildFeedbackCard(),
                    if (_isProcessing) _buildProcessingIndicator(),
                  ],
                ),
              ),
            ),
            _buildRecordingControls(),
          ],
        ),
      ),
    );
  }

  Widget _buildTargetPhraseCard() {
    return Card(
      elevation: 4,
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          children: [
            const Text(
              'Say this phrase:',
              style: TextStyle(fontSize: 16, fontWeight: FontWeight.w500),
            ),
            const SizedBox(height: 12),
            Text(
              widget.targetPhrase,
              style: const TextStyle(
                fontSize: 32,
                fontWeight: FontWeight.bold,
              ),
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: 8),
            Text(
              'Attempt: $_attemptCount',
              style: TextStyle(
                fontSize: 14,
                color: Colors.grey[600],
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildHintsCard() {
    return Card(
      color: Colors.blue[50],
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(Icons.lightbulb_outline, color: Colors.blue[700]),
                const SizedBox(width: 8),
                Text(
                  'Practice Tips',
                  style: TextStyle(
                    fontSize: 16,
                    fontWeight: FontWeight.bold,
                    color: Colors.blue[700],
                  ),
                ),
              ],
            ),
            const SizedBox(height: 12),
            const Text('• Listen to native pronunciation first'),
            const Text('• Focus on pitch changes'),
            const Text('• Record in a quiet environment'),
            const Text('• Speak clearly and naturally'),
          ],
        ),
      ),
    );
  }

  Widget _buildWaveformCard() {
    return Card(
      elevation: 4,
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          children: [
            const Text(
              'Audio Waveform',
              style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 16),
            SizedBox(
              height: 120,
              child: WaveformVisualizer(
                waveformData: _waveformData,
                isRecording: _isRecording,
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildFeedbackCard() {
    return ToneFeedbackDisplay(
      analysis: _toneAnalysis!,
      targetPhrase: widget.targetPhrase,
      onRetry: _retryRecording,
    );
  }

  Widget _buildProcessingIndicator() {
    return const Card(
      child: Padding(
        padding: EdgeInsets.all(24),
        child: Column(
          children: [
            CircularProgressIndicator(),
            SizedBox(height: 16),
            Text(
              'Analyzing your tone...',
              style: TextStyle(fontSize: 16),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildRecordingControls() {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.white,
        boxShadow: [
          BoxShadow(
            color: Colors.black.withOpacity(0.1),
            blurRadius: 10,
            offset: const Offset(0, -2),
          ),
        ],
      ),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceEvenly,
        children: [
          if (_toneAnalysis != null)
            ElevatedButton.icon(
              onPressed: _retryRecording,
              icon: const Icon(Icons.refresh),
              label: const Text('Try Again'),
              style: ElevatedButton.styleFrom(
                padding: const EdgeInsets.symmetric(
                  horizontal: 24,
                  vertical: 16,
                ),
              ),
            ),
          FloatingActionButton.large(
            onPressed: _isProcessing
                ? null
                : (_isRecording ? _stopRecording : _startRecording),
            backgroundColor: _isRecording ? Colors.red : Colors.blue,
            child: Icon(
              _isRecording ? Icons.stop : Icons.mic,
              size: 32,
            ),
          ),
          if (_toneAnalysis != null)
            ElevatedButton.icon(
              onPressed: () => Navigator.pop(context, _toneAnalysis),
              icon: const Icon(Icons.check),
              label: const Text('Done'),
              style: ElevatedButton.styleFrom(
                backgroundColor: Colors.green,
                padding: const EdgeInsets.symmetric(
                  horizontal: 24,
                  vertical: 16,
                ),
              ),
            ),
        ],
      ),
    );
  }

  void _showAttemptHistory(BuildContext context) {
    showModalBottomSheet(
      context: context,
      builder: (context) => Container(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            const Text(
              'Attempt History',
              style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 16),
            Expanded(
              child: _attemptHistory.isEmpty
                  ? const Center(child: Text('No attempts yet'))
                  : ListView.builder(
                      itemCount: _attemptHistory.length,
                      itemBuilder: (context, index) {
                        final attempt = _attemptHistory[index];
                        return Card(
                          child: ListTile(
                            leading: CircleAvatar(
                              child: Text('${attempt['attempt']}'),
                            ),
                            title: Text(
                                'Score: ${attempt['score'].toStringAsFixed(1)}%'),
                            subtitle:
                                Text(_formatTimestamp(attempt['timestamp'])),
                            trailing: Icon(
                              attempt['score'] >= 80
                                  ? Icons.check_circle
                                  : Icons.info_outline,
                              color: attempt['score'] >= 80
                                  ? Colors.green
                                  : Colors.orange,
                            ),
                          ),
                        );
                      },
                    ),
            ),
          ],
        ),
      ),
    );
  }

  String _formatTimestamp(DateTime timestamp) {
    return '${timestamp.hour}:${timestamp.minute.toString().padLeft(2, '0')}';
  }
}
