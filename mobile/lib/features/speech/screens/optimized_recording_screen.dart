import 'package:flutter/material.dart';
import 'dart:async';
import 'dart:io';
import 'package:path_provider/path_provider.dart';
import '../services/audio_recording_service.dart';
import '../services/audio_optimization_service.dart';
import '../widgets/audio_quality_indicator.dart';

class OptimizedRecordingScreen extends StatefulWidget {
  final String title;
  final Function(File audioFile, AudioQualityReport quality)?
      onRecordingComplete;

  const OptimizedRecordingScreen({
    Key? key,
    this.title = 'Record Audio',
    this.onRecordingComplete,
  }) : super(key: key);

  @override
  State<OptimizedRecordingScreen> createState() =>
      _OptimizedRecordingScreenState();
}

class _OptimizedRecordingScreenState extends State<OptimizedRecordingScreen> {
  final AudioRecordingService _recordingService = AudioRecordingService();
  final AudioOptimizationService _optimizationService =
      AudioOptimizationService();

  bool _isRecording = false;
  bool _isProcessing = false;
  double _recordingDuration = 0;
  Timer? _durationTimer;
  File? _recordedFile;
  AudioQualityReport? _qualityReport;
  bool _autoOptimize = true;
  bool _noiseReduction = true;
  bool _autoGain = true;
  bool _removeSilence = true;

  @override
  void dispose() {
    _durationTimer?.cancel();
    super.dispose();
  }

  Future<void> _startRecording() async {
    try {
      await _recordingService.startRecording();

      setState(() {
        _isRecording = true;
        _recordingDuration = 0;
        _qualityReport = null;
      });

      _durationTimer =
          Timer.periodic(const Duration(milliseconds: 100), (timer) {
        setState(() => _recordingDuration += 0.1);
      });
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Recording error: $e')),
      );
    }
  }

  Future<void> _stopRecording() async {
    _durationTimer?.cancel();

    setState(() {
      _isRecording = false;
      _isProcessing = true;
    });

    try {
      final audioData = await _recordingService.stopRecording();

      // Analyze quality first
      final quality = await _optimizationService.analyzeAudioQuality(audioData);

      setState(() => _qualityReport = quality);

      if (!quality.isAcceptable) {
        _showQualityWarning(quality);
        setState(() => _isProcessing = false);
        return;
      }

      // Process audio if auto-optimize is enabled
      var processedData = audioData;
      if (_autoOptimize) {
        processedData = await _optimizationService.processInBackground(
          audioData,
          noiseReduction: _noiseReduction,
          autoGain: _autoGain,
          removeSilence: _removeSilence,
        );
      }

      // Save processed audio
      final dir = await getTemporaryDirectory();
      final file = File(
        '${dir.path}/recording_${DateTime.now().millisecondsSinceEpoch}.wav',
      );
      await file.writeAsBytes(processedData);

      setState(() {
        _recordedFile = file;
        _isProcessing = false;
      });

      widget.onRecordingComplete?.call(file, quality);
    } catch (e) {
      setState(() => _isProcessing = false);
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Processing error: $e')),
      );
    }
  }

  void _showQualityWarning(AudioQualityReport quality) {
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: const Row(
          children: [
            Icon(Icons.warning_amber, color: Colors.orange),
            SizedBox(width: 8),
            Text('Audio Quality Issues'),
          ],
        ),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text('The recording has quality issues:'),
            const SizedBox(height: 12),
            ...quality.issues.map((issue) => Padding(
                  padding: const EdgeInsets.only(left: 8, top: 4),
                  child: Text('• $issue'),
                )),
            const SizedBox(height: 12),
            const Text('Would you like to try recording again?'),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () {
              Navigator.pop(context);
              setState(() => _qualityReport = null);
            },
            child: const Text('Keep Recording'),
          ),
          ElevatedButton(
            onPressed: () {
              Navigator.pop(context);
              setState(() => _qualityReport = null);
              _startRecording();
            },
            child: const Text('Record Again'),
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(widget.title),
        actions: [
          IconButton(
            icon: const Icon(Icons.settings),
            onPressed: _showSettings,
          ),
        ],
      ),
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              if (_isRecording) _buildRecordingIndicator(),
              if (_isProcessing) _buildProcessingIndicator(),
              if (_qualityReport != null) ...[
                Expanded(
                  child: SingleChildScrollView(
                    child: AudioQualityIndicator(report: _qualityReport!),
                  ),
                ),
              ],
              if (!_isRecording && !_isProcessing && _qualityReport == null)
                Expanded(
                  child: Center(
                    child: Column(
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        Icon(
                          Icons.mic_none,
                          size: 80,
                          color: Colors.grey[400],
                        ),
                        const SizedBox(height: 24),
                        Text(
                          'Tap to start recording',
                          style: TextStyle(
                            fontSize: 18,
                            color: Colors.grey[600],
                          ),
                        ),
                        const SizedBox(height: 12),
                        if (_autoOptimize) ...[
                          const Text(
                            'Auto-optimization enabled:',
                            style: TextStyle(fontSize: 14),
                          ),
                          const SizedBox(height: 8),
                          Wrap(
                            spacing: 8,
                            children: [
                              if (_noiseReduction)
                                const Chip(
                                  label: Text('Noise Reduction'),
                                  avatar:
                                      Icon(Icons.noise_control_off, size: 16),
                                ),
                              if (_autoGain)
                                const Chip(
                                  label: Text('Auto Gain'),
                                  avatar: Icon(Icons.volume_up, size: 16),
                                ),
                              if (_removeSilence)
                                const Chip(
                                  label: Text('Remove Silence'),
                                  avatar: Icon(Icons.timer_off, size: 16),
                                ),
                            ],
                          ),
                        ],
                      ],
                    ),
                  ),
                ),
              const SizedBox(height: 16),
              _buildRecordButton(),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildRecordingIndicator() {
    return Card(
      color: Colors.red[50],
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          children: [
            const Icon(Icons.fiber_manual_record, color: Colors.red, size: 48),
            const SizedBox(height: 16),
            Text(
              'Recording...',
              style: TextStyle(
                fontSize: 20,
                fontWeight: FontWeight.bold,
                color: Colors.red[700],
              ),
            ),
            const SizedBox(height: 8),
            Text(
              '${_recordingDuration.toStringAsFixed(1)}s',
              style: const TextStyle(fontSize: 32, fontWeight: FontWeight.bold),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildProcessingIndicator() {
    return const Card(
      child: Padding(
        padding: EdgeInsets.all(32),
        child: Column(
          children: [
            CircularProgressIndicator(),
            SizedBox(height: 16),
            Text(
              'Optimizing audio...',
              style: TextStyle(fontSize: 16),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildRecordButton() {
    return SizedBox(
      height: 80,
      child: ElevatedButton(
        onPressed: _isProcessing
            ? null
            : (_isRecording ? _stopRecording : _startRecording),
        style: ElevatedButton.styleFrom(
          backgroundColor: _isRecording ? Colors.red : Colors.blue,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(16),
          ),
        ),
        child: Row(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(
              _isRecording ? Icons.stop : Icons.mic,
              size: 32,
            ),
            const SizedBox(width: 12),
            Text(
              _isRecording ? 'Stop Recording' : 'Start Recording',
              style: const TextStyle(fontSize: 20),
            ),
          ],
        ),
      ),
    );
  }

  void _showSettings() {
    showModalBottomSheet(
      context: context,
      builder: (context) => StatefulBuilder(
        builder: (context, setModalState) => Container(
          padding: const EdgeInsets.all(16),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              const Text(
                'Recording Settings',
                style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold),
              ),
              const SizedBox(height: 16),
              SwitchListTile(
                title: const Text('Auto-Optimization'),
                subtitle: const Text('Automatically enhance audio quality'),
                value: _autoOptimize,
                onChanged: (value) {
                  setModalState(() => _autoOptimize = value);
                  setState(() => _autoOptimize = value);
                },
              ),
              if (_autoOptimize) ...[
                SwitchListTile(
                  title: const Text('Noise Reduction'),
                  subtitle: const Text('Remove background noise'),
                  value: _noiseReduction,
                  onChanged: (value) {
                    setModalState(() => _noiseReduction = value);
                    setState(() => _noiseReduction = value);
                  },
                ),
                SwitchListTile(
                  title: const Text('Automatic Gain Control'),
                  subtitle: const Text('Normalize volume levels'),
                  value: _autoGain,
                  onChanged: (value) {
                    setModalState(() => _autoGain = value);
                    setState(() => _autoGain = value);
                  },
                ),
                SwitchListTile(
                  title: const Text('Remove Silence'),
                  subtitle: const Text('Trim silent parts'),
                  value: _removeSilence,
                  onChanged: (value) {
                    setModalState(() => _removeSilence = value);
                    setState(() => _removeSilence = value);
                  },
                ),
              ],
            ],
          ),
        ),
      ),
    );
  }
}
