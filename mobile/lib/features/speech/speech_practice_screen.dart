import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:permission_handler/permission_handler.dart';
import 'package:flutter_sound/flutter_sound.dart';
import 'package:path_provider/path_provider.dart';
import 'screens/tone_practice_screen.dart';
import 'screens/tone_game_menu_screen.dart';
import 'screens/native_speaker_library_screen.dart';

// Speech practice state
enum RecordingState { idle, recording, processing, completed }

class SpeechPracticeNotifier extends StateNotifier<RecordingState> {
  SpeechPracticeNotifier() : super(RecordingState.idle);

  void setRecording() => state = RecordingState.recording;
  void setProcessing() => state = RecordingState.processing;
  void setCompleted() => state = RecordingState.completed;
  void reset() => state = RecordingState.idle;
}

final speechPracticeProvider =
    StateNotifierProvider<SpeechPracticeNotifier, RecordingState>((ref) {
  return SpeechPracticeNotifier();
});

// Speech practice screen
class SpeechPracticeScreen extends ConsumerStatefulWidget {
  const SpeechPracticeScreen({Key? key}) : super(key: key);

  @override
  ConsumerState<SpeechPracticeScreen> createState() =>
      _SpeechPracticeScreenState();
}

class _SpeechPracticeScreenState extends ConsumerState<SpeechPracticeScreen> {
  final FlutterSoundRecorder _recorder = FlutterSoundRecorder();
  bool _isRecorderInitialized = false;
  String? _recordingPath;

  // Practice phrase
  final String _practicePhrase = "Hello, how are you today?";
  final String _language = "English";

  // Results (mock data for now)
  double? _accuracyScore;
  double? _pronunciationScore;
  double? _fluencyScore;
  List<WordFeedback>? _wordFeedback;

  @override
  void initState() {
    super.initState();
    _initRecorder();
  }

  Future<void> _initRecorder() async {
    final status = await Permission.microphone.request();
    if (status != PermissionStatus.granted) {
      throw RecordingPermissionException('Microphone permission not granted');
    }

    await _recorder.openRecorder();
    setState(() {
      _isRecorderInitialized = true;
    });
  }

  Future<void> _startRecording() async {
    if (!_isRecorderInitialized) return;

    final directory = await getApplicationDocumentsDirectory();
    _recordingPath =
        '${directory.path}/speech_${DateTime.now().millisecondsSinceEpoch}.aac';

    await _recorder.startRecorder(
      toFile: _recordingPath,
      codec: Codec.aacADTS,
    );

    ref.read(speechPracticeProvider.notifier).setRecording();
  }

  Future<void> _stopRecording() async {
    if (!_isRecorderInitialized) return;

    await _recorder.stopRecorder();
    ref.read(speechPracticeProvider.notifier).setProcessing();

    // Simulate API call for speech analysis
    await _analyzeSpeech();
  }

  Future<void> _analyzeSpeech() async {
    // Simulate processing time
    await Future.delayed(const Duration(seconds: 2));

    // TODO: Send audio to backend for Azure Speech analysis
    // For now, using mock data
    setState(() {
      _accuracyScore = 85.0;
      _pronunciationScore = 88.0;
      _fluencyScore = 82.0;
      _wordFeedback = [
        WordFeedback(word: 'Hello', accuracy: 95, errorType: null),
        WordFeedback(word: 'how', accuracy: 85, errorType: 'Mispronunciation'),
        WordFeedback(word: 'are', accuracy: 90, errorType: null),
        WordFeedback(word: 'you', accuracy: 78, errorType: 'Mispronunciation'),
        WordFeedback(word: 'today', accuracy: 88, errorType: null),
      ];
    });

    ref.read(speechPracticeProvider.notifier).setCompleted();
  }

  void _reset() {
    setState(() {
      _accuracyScore = null;
      _pronunciationScore = null;
      _fluencyScore = null;
      _wordFeedback = null;
      _recordingPath = null;
    });
    ref.read(speechPracticeProvider.notifier).reset();
  }

  @override
  void dispose() {
    _recorder.closeRecorder();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final recordingState = ref.watch(speechPracticeProvider);

    return Scaffold(
      appBar: AppBar(
        title: const Text('Speech Practice'),
        actions: [
          IconButton(
            icon: const Icon(Icons.library_music),
            tooltip: 'Native Speaker Library',
            onPressed: () {
              Navigator.push(
                context,
                MaterialPageRoute(
                  builder: (context) => const NativeSpeakerLibraryScreen(
                    language: 'mandarin',
                  ),
                ),
              );
            },
          ),
          IconButton(
            icon: const Icon(Icons.games),
            tooltip: 'Tone Games',
            onPressed: () {
              Navigator.push(
                context,
                MaterialPageRoute(
                  builder: (context) => const ToneGameMenuScreen(),
                ),
              );
            },
          ),
          IconButton(
            icon: const Icon(Icons.music_note),
            tooltip: 'Tone Practice',
            onPressed: () {
              Navigator.push(
                context,
                MaterialPageRoute(
                  builder: (context) => const TonePracticeScreen(
                    targetTone: 'flat',
                    language: 'mandarin',
                  ),
                ),
              );
            },
          ),
          if (recordingState == RecordingState.completed)
            IconButton(
              icon: const Icon(Icons.refresh),
              onPressed: _reset,
            ),
        ],
      ),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(24.0),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              // Language indicator
              Container(
                padding:
                    const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                decoration: BoxDecoration(
                  color: Colors.blue.withOpacity(0.1),
                  borderRadius: BorderRadius.circular(20),
                ),
                child: Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    const Icon(Icons.language, size: 16, color: Colors.blue),
                    const SizedBox(width: 8),
                    Text(
                      _language,
                      style: const TextStyle(
                        color: Colors.blue,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 24),

              // Practice phrase card
              Card(
                elevation: 2,
                child: Padding(
                  padding: const EdgeInsets.all(20.0),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          const Icon(Icons.record_voice_over,
                              color: Colors.blue),
                          const SizedBox(width: 8),
                          const Text(
                            'Practice Phrase',
                            style: TextStyle(
                              fontSize: 16,
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 16),
                      Text(
                        _practicePhrase,
                        style: const TextStyle(
                          fontSize: 24,
                          fontWeight: FontWeight.w500,
                        ),
                      ),
                    ],
                  ),
                ),
              ),
              const SizedBox(height: 32),

              // Recording controls
              if (recordingState == RecordingState.idle ||
                  recordingState == RecordingState.recording)
                _buildRecordingControls(recordingState),

              // Processing indicator
              if (recordingState == RecordingState.processing)
                _buildProcessingIndicator(),

              // Results
              if (recordingState == RecordingState.completed &&
                  _accuracyScore != null)
                _buildResults(),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildRecordingControls(RecordingState state) {
    final isRecording = state == RecordingState.recording;

    return Column(
      children: [
        // Microphone button
        GestureDetector(
          onTap: isRecording ? _stopRecording : _startRecording,
          child: Container(
            width: 120,
            height: 120,
            decoration: BoxDecoration(
              shape: BoxShape.circle,
              color: isRecording ? Colors.red : Colors.blue,
              boxShadow: [
                BoxShadow(
                  color:
                      (isRecording ? Colors.red : Colors.blue).withOpacity(0.3),
                  blurRadius: 20,
                  spreadRadius: 5,
                ),
              ],
            ),
            child: Icon(
              isRecording ? Icons.stop : Icons.mic,
              size: 60,
              color: Colors.white,
            ),
          ),
        ),
        const SizedBox(height: 24),
        Text(
          isRecording ? 'Tap to Stop Recording' : 'Tap to Start Recording',
          style: TextStyle(
            fontSize: 18,
            fontWeight: FontWeight.w600,
            color: Colors.grey[700],
          ),
        ),
        if (isRecording) ...[
          const SizedBox(height: 16),
          const Text(
            '🔴 Recording...',
            style: TextStyle(
              fontSize: 16,
              color: Colors.red,
              fontWeight: FontWeight.w500,
            ),
          ),
        ],
      ],
    );
  }

  Widget _buildProcessingIndicator() {
    return Column(
      children: [
        const CircularProgressIndicator(),
        const SizedBox(height: 24),
        Text(
          'Analyzing your pronunciation...',
          style: TextStyle(
            fontSize: 18,
            fontWeight: FontWeight.w600,
            color: Colors.grey[700],
          ),
        ),
      ],
    );
  }

  Widget _buildResults() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        // Overall scores
        Row(
          children: [
            Expanded(
              child: _buildScoreCard(
                'Accuracy',
                _accuracyScore!,
                Icons.check_circle_outline,
                Colors.green,
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: _buildScoreCard(
                'Pronunciation',
                _pronunciationScore!,
                Icons.record_voice_over,
                Colors.blue,
              ),
            ),
          ],
        ),
        const SizedBox(height: 12),
        Row(
          children: [
            Expanded(
              child: _buildScoreCard(
                'Fluency',
                _fluencyScore!,
                Icons.speed,
                Colors.purple,
              ),
            ),
            const SizedBox(width: 12),
            Expanded(child: Container()), // Spacer
          ],
        ),
        const SizedBox(height: 24),

        // Word-by-word feedback
        Card(
          child: Padding(
            padding: const EdgeInsets.all(16.0),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Row(
                  children: [
                    Icon(Icons.format_list_bulleted, color: Colors.blue),
                    SizedBox(width: 8),
                    Text(
                      'Word-by-Word Analysis',
                      style: TextStyle(
                        fontSize: 18,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 16),
                ..._wordFeedback!
                    .map((feedback) => _buildWordFeedbackItem(feedback))
                    .toList(),
              ],
            ),
          ),
        ),
        const SizedBox(height: 24),

        // Try again button
        SizedBox(
          height: 56,
          child: ElevatedButton.icon(
            onPressed: _reset,
            icon: const Icon(Icons.replay),
            label: const Text(
              'Try Again',
              style: TextStyle(fontSize: 18, fontWeight: FontWeight.w600),
            ),
            style: ElevatedButton.styleFrom(
              backgroundColor: Colors.blue,
              foregroundColor: Colors.white,
            ),
          ),
        ),
      ],
    );
  }

  Widget _buildScoreCard(
      String label, double score, IconData icon, Color color) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          children: [
            Icon(icon, color: color, size: 32),
            const SizedBox(height: 8),
            Text(
              '${score.toInt()}%',
              style: TextStyle(
                fontSize: 28,
                fontWeight: FontWeight.bold,
                color: color,
              ),
            ),
            Text(
              label,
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

  Widget _buildWordFeedbackItem(WordFeedback feedback) {
    final hasError = feedback.errorType != null;
    final color = feedback.accuracy >= 90
        ? Colors.green
        : (feedback.accuracy >= 70 ? Colors.orange : Colors.red);

    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 8.0),
      child: Row(
        children: [
          Expanded(
            flex: 2,
            child: Text(
              feedback.word,
              style: const TextStyle(
                fontSize: 16,
                fontWeight: FontWeight.w600,
              ),
            ),
          ),
          Expanded(
            flex: 1,
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
              decoration: BoxDecoration(
                color: color.withOpacity(0.1),
                borderRadius: BorderRadius.circular(12),
              ),
              child: Text(
                '${feedback.accuracy}%',
                textAlign: TextAlign.center,
                style: TextStyle(
                  color: color,
                  fontWeight: FontWeight.bold,
                ),
              ),
            ),
          ),
          Expanded(
            flex: 2,
            child: Text(
              hasError ? feedback.errorType! : '✓ Good',
              textAlign: TextAlign.right,
              style: TextStyle(
                color: hasError ? Colors.red : Colors.green,
                fontSize: 14,
              ),
            ),
          ),
        ],
      ),
    );
  }
}

// Models
class WordFeedback {
  final String word;
  final int accuracy;
  final String? errorType;

  WordFeedback({
    required this.word,
    required this.accuracy,
    this.errorType,
  });
}
