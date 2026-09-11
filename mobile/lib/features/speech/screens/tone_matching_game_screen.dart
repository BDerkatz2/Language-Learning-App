import 'package:flutter/material.dart';
import 'dart:async';
import 'dart:typed_data';
import '../models/tone_game_models.dart';
import '../services/tone_game_service.dart';
import '../services/tone_analysis_service.dart';
import '../services/audio_recording_service.dart';
import '../widgets/tone_visualization_widget.dart';

class ToneMatchingGameScreen extends StatefulWidget {
  final String language;
  final DifficultyLevel difficulty;

  const ToneMatchingGameScreen({
    super.key,
    this.language = 'mandarin',
    this.difficulty = DifficultyLevel.beginner,
  });

  @override
  State<ToneMatchingGameScreen> createState() => _ToneMatchingGameScreenState();
}

class _ToneMatchingGameScreenState extends State<ToneMatchingGameScreen> {
  final ToneGameService _gameService = ToneGameService();
  final ToneAnalysisService _analysisService = ToneAnalysisService(
    baseUrl: 'http://10.0.2.2:8000',
  );
  final AudioRecordingService _audioService = AudioRecordingService();

  late GameSession _session;
  List<ToneChallenge> _challenges = [];
  int _currentChallengeIndex = 0;
  bool _isRecording = false;
  bool _isPlayingExample = false;
  bool _showingResult = false;
  ChallengeResult? _currentResult;

  List<double> _pitchHistory = [];
  double? _currentPitch;
  String? _detectedTone;
  Stopwatch _challengeTimer = Stopwatch();

  @override
  void initState() {
    super.initState();
    _initializeGame();
  }

  @override
  void dispose() {
    _audioService.dispose();
    super.dispose();
  }

  void _initializeGame() {
    _challenges = _gameService.getChallenges(
      type: GameType.toneMatching,
      language: widget.language,
      difficulty: widget.difficulty,
      count: 10,
    );

    _session = GameSession(
      id: DateTime.now().millisecondsSinceEpoch.toString(),
      type: GameType.toneMatching,
      difficulty: widget.difficulty,
      language: widget.language,
      startTime: DateTime.now(),
      results: [],
      currentChallengeIndex: 0,
      totalScore: 0,
      streak: 0,
      maxStreak: 0,
    );

    _challengeTimer.start();
  }

  ToneChallenge get _currentChallenge => _challenges[_currentChallengeIndex];

  Future<void> _playExample() async {
    setState(() => _isPlayingExample = true);
    // TODO: Play native speaker audio for _currentChallenge.targetWord
    await Future.delayed(const Duration(seconds: 2));
    setState(() => _isPlayingExample = false);
  }

  Future<void> _startRecording() async {
    await _audioService.startRecording();
    setState(() {
      _isRecording = true;
      _pitchHistory.clear();
      _currentPitch = null;
      _detectedTone = null;
    });

    // Simulate real-time pitch updates
    Timer.periodic(const Duration(milliseconds: 100), (timer) {
      if (!_isRecording) {
        timer.cancel();
        return;
      }
      // TODO: Get actual pitch from audio
      setState(() {
        _currentPitch = 200 + (50 * (DateTime.now().millisecond % 10));
        _pitchHistory.add(_currentPitch!);
        if (_pitchHistory.length > 50) {
          _pitchHistory.removeAt(0);
        }
      });
    });
  }

  Future<void> _stopRecording() async {
    final audioData = await _audioService.stopRecording();
    setState(() => _isRecording = false);
    _challengeTimer.stop();

    await _analyzeRecording(audioData);
  }

  Future<void> _analyzeRecording(Uint8List audioData) async {
    try {
      final result = await _analysisService.analyzeTone(
        audioData: audioData,
        targetTone: _currentChallenge.targetTone,
        language: widget.language,
      );

      final detectedTone = result.detectedTone ?? 'unknown';
      final isCorrect = detectedTone == _currentChallenge.correctAnswer;
      final confidence =
          result.similarityScore; // Use similarity score as confidence
      final timeSpent = _challengeTimer.elapsedMilliseconds;

      final points = _gameService.calculateScore(
        isCorrect: isCorrect,
        confidence: confidence,
        timeSpentMs: timeSpent,
        basePoints: _currentChallenge.points,
        streak: _session.streak,
      );

      final challengeResult = ChallengeResult(
        challengeId: _currentChallenge.id,
        userAnswer: detectedTone,
        correctAnswer: _currentChallenge.correctAnswer,
        isCorrect: isCorrect,
        confidence: confidence,
        timeSpentMs: timeSpent,
        pointsEarned: points,
        timestamp: DateTime.now(),
      );

      setState(() {
        _currentResult = challengeResult;
        _detectedTone = result.detectedTone;
        _showingResult = true;
        _session.results.add(challengeResult);
        _session.totalScore += points;

        if (isCorrect) {
          _session.streak++;
          if (_session.streak > _session.maxStreak) {
            _session.maxStreak = _session.streak;
          }
        } else {
          _session.streak = 0;
        }
      });
    } catch (e) {
      _showError('Failed to analyze recording: $e');
    }
  }

  void _nextChallenge() {
    setState(() {
      _currentChallengeIndex++;
      _showingResult = false;
      _currentResult = null;
      _pitchHistory.clear();
      _currentPitch = null;
      _detectedTone = null;
      _challengeTimer.reset();
      _challengeTimer.start();
    });

    if (_currentChallengeIndex >= _challenges.length) {
      _finishGame();
    }
  }

  void _finishGame() {
    _session.endTime = DateTime.now();
    Navigator.of(context).pushReplacement(
      MaterialPageRoute(
        builder: (context) => GameSummaryScreen(session: _session),
      ),
    );
  }

  void _showError(String message) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(message)),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Tone Matching Game'),
        actions: [
          Padding(
            padding: const EdgeInsets.all(8.0),
            child: Center(
              child: Text(
                'Score: ${_session.totalScore}',
                style:
                    const TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
              ),
            ),
          ),
        ],
      ),
      body: _buildBody(),
    );
  }

  Widget _buildBody() {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(16.0),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          _buildProgressBar(),
          const SizedBox(height: 16),
          _buildStreakIndicator(),
          const SizedBox(height: 24),
          _buildChallengeCard(),
          const SizedBox(height: 24),
          _buildVisualization(),
          const SizedBox(height: 24),
          _buildControls(),
          if (_showingResult) ...[
            const SizedBox(height: 24),
            _buildResultCard(),
          ],
        ],
      ),
    );
  }

  Widget _buildProgressBar() {
    final progress = (_currentChallengeIndex + 1) / _challenges.length;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Challenge ${_currentChallengeIndex + 1} of ${_challenges.length}',
          style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w500),
        ),
        const SizedBox(height: 8),
        LinearProgressIndicator(
          value: progress,
          backgroundColor: Colors.grey[300],
          valueColor: const AlwaysStoppedAnimation<Color>(Colors.blue),
          minHeight: 8,
        ),
      ],
    );
  }

  Widget _buildStreakIndicator() {
    if (_session.streak == 0) return const SizedBox.shrink();

    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
      decoration: BoxDecoration(
        color: Colors.orange[100],
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: Colors.orange, width: 2),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          const Icon(Icons.local_fire_department,
              color: Colors.orange, size: 24),
          const SizedBox(width: 8),
          Text(
            '${_session.streak} streak!',
            style: const TextStyle(
              fontSize: 18,
              fontWeight: FontWeight.bold,
              color: Colors.orange,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildChallengeCard() {
    return Card(
      elevation: 4,
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          children: [
            const Text(
              'Listen and repeat:',
              style: TextStyle(fontSize: 16, color: Colors.grey),
            ),
            const SizedBox(height: 8),
            Text(
              _currentChallenge.targetWord,
              style: const TextStyle(fontSize: 48, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 16),
            ElevatedButton.icon(
              onPressed: _isPlayingExample ? null : _playExample,
              icon:
                  Icon(_isPlayingExample ? Icons.volume_up : Icons.play_arrow),
              label: Text(_isPlayingExample ? 'Playing...' : 'Play Example'),
              style: ElevatedButton.styleFrom(
                padding:
                    const EdgeInsets.symmetric(horizontal: 32, vertical: 16),
              ),
            ),
            if (_currentChallenge.hint != null) ...[
              const SizedBox(height: 16),
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: Colors.blue[50],
                  borderRadius: BorderRadius.circular(8),
                ),
                child: Row(
                  children: [
                    const Icon(Icons.lightbulb_outline, color: Colors.blue),
                    const SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        _currentChallenge.hint!,
                        style: const TextStyle(color: Colors.blue),
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ],
        ),
      ),
    );
  }

  Widget _buildVisualization() {
    return Card(
      elevation: 4,
      child: Container(
        height: 200,
        padding: const EdgeInsets.all(16),
        child: ToneVisualizationWidget(
          status: _isRecording ? 'listening' : 'okay',
          pitchHistory: _pitchHistory,
          currentPitch: _currentPitch,
          targetPitch: null,
          isRecording: _isRecording,
        ),
      ),
    );
  }

  Widget _buildControls() {
    if (_showingResult) {
      return ElevatedButton(
        onPressed: _nextChallenge,
        style: ElevatedButton.styleFrom(
          padding: const EdgeInsets.symmetric(vertical: 20),
          backgroundColor: Colors.green,
        ),
        child: const Text(
          'Next Challenge',
          style: TextStyle(fontSize: 18),
        ),
      );
    }

    return Column(
      children: [
        GestureDetector(
          onTapDown: (_) => _startRecording(),
          onTapUp: (_) => _stopRecording(),
          onTapCancel: () => _stopRecording(),
          child: Container(
            width: 100,
            height: 100,
            decoration: BoxDecoration(
              shape: BoxShape.circle,
              color: _isRecording ? Colors.red : Colors.blue,
              boxShadow: _isRecording
                  ? [
                      BoxShadow(
                        color: Colors.red.withOpacity(0.5),
                        spreadRadius: 10,
                        blurRadius: 20,
                      ),
                    ]
                  : [],
            ),
            child: Icon(
              _isRecording ? Icons.mic : Icons.mic_none,
              size: 50,
              color: Colors.white,
            ),
          ),
        ),
        const SizedBox(height: 16),
        Text(
          _isRecording ? 'Recording...' : 'Hold to record your answer',
          style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w500),
        ),
      ],
    );
  }

  Widget _buildResultCard() {
    final result = _currentResult!;
    final isCorrect = result.isCorrect;

    return Card(
      elevation: 4,
      color: isCorrect ? Colors.green[50] : Colors.red[50],
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          children: [
            Icon(
              isCorrect ? Icons.check_circle : Icons.cancel,
              size: 64,
              color: isCorrect ? Colors.green : Colors.red,
            ),
            const SizedBox(height: 16),
            Text(
              isCorrect ? 'Correct!' : 'Try Again',
              style: TextStyle(
                fontSize: 24,
                fontWeight: FontWeight.bold,
                color: isCorrect ? Colors.green : Colors.red,
              ),
            ),
            const SizedBox(height: 8),
            Text(
              'You said: ${result.userAnswer}',
              style: const TextStyle(fontSize: 16),
            ),
            Text(
              'Correct answer: ${result.correctAnswer}',
              style: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 16),
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceAround,
              children: [
                _buildStatChip('Points', '${result.pointsEarned}'),
                _buildStatChip('Confidence',
                    '${(result.confidence * 100).toStringAsFixed(0)}%'),
                _buildStatChip('Time',
                    '${(result.timeSpentMs / 1000).toStringAsFixed(1)}s'),
              ],
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildStatChip(String label, String value) {
    return Column(
      children: [
        Text(
          value,
          style: const TextStyle(fontSize: 20, fontWeight: FontWeight.bold),
        ),
        Text(
          label,
          style: const TextStyle(fontSize: 12, color: Colors.grey),
        ),
      ],
    );
  }
}

class GameSummaryScreen extends StatelessWidget {
  final GameSession session;

  const GameSummaryScreen({super.key, required this.session});

  @override
  Widget build(BuildContext context) {
    final accuracy = session.accuracy;
    final duration = session.duration;

    return Scaffold(
      appBar: AppBar(
        title: const Text('Game Complete!'),
      ),
      body: Padding(
        padding: const EdgeInsets.all(24.0),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const Icon(
              Icons.emoji_events,
              size: 100,
              color: Colors.amber,
            ),
            const SizedBox(height: 24),
            const Text(
              'Great Job!',
              style: TextStyle(fontSize: 32, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 32),
            _buildSummaryCard(
                'Total Score', '${session.totalScore}', Icons.stars),
            const SizedBox(height: 16),
            _buildSummaryCard('Accuracy',
                '${(accuracy * 100).toStringAsFixed(0)}%', Icons.analytics),
            const SizedBox(height: 16),
            _buildSummaryCard('Max Streak', '${session.maxStreak}',
                Icons.local_fire_department),
            const SizedBox(height: 16),
            _buildSummaryCard(
                'Time',
                '${duration.inMinutes}:${(duration.inSeconds % 60).toString().padLeft(2, '0')}',
                Icons.timer),
            const SizedBox(height: 32),
            ElevatedButton(
              onPressed: () {
                Navigator.of(context).pop();
              },
              style: ElevatedButton.styleFrom(
                padding:
                    const EdgeInsets.symmetric(horizontal: 48, vertical: 16),
              ),
              child: const Text('Back to Menu', style: TextStyle(fontSize: 18)),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildSummaryCard(String label, String value, IconData icon) {
    return Card(
      elevation: 4,
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Row(
          children: [
            Icon(icon, size: 32, color: Colors.blue),
            const SizedBox(width: 16),
            Expanded(
              child: Text(
                label,
                style: const TextStyle(fontSize: 18),
              ),
            ),
            Text(
              value,
              style: const TextStyle(fontSize: 24, fontWeight: FontWeight.bold),
            ),
          ],
        ),
      ),
    );
  }
}
