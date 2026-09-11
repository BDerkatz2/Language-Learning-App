import 'package:flutter/material.dart';
import '../models/tone_game_models.dart';
import '../services/tone_game_service.dart';

class MinimalPairGameScreen extends StatefulWidget {
  final String language;
  final DifficultyLevel difficulty;

  const MinimalPairGameScreen({
    super.key,
    this.language = 'mandarin',
    this.difficulty = DifficultyLevel.beginner,
  });

  @override
  State<MinimalPairGameScreen> createState() => _MinimalPairGameScreenState();
}

class _MinimalPairGameScreenState extends State<MinimalPairGameScreen> {
  final ToneGameService _gameService = ToneGameService();

  late GameSession _session;
  List<ToneChallenge> _challenges = [];
  int _currentChallengeIndex = 0;
  bool _isPlayingAudio = false;
  bool _showingResult = false;
  String? _selectedAnswer;
  ChallengeResult? _currentResult;
  Stopwatch _challengeTimer = Stopwatch();

  @override
  void initState() {
    super.initState();
    _initializeGame();
  }

  void _initializeGame() {
    _challenges = _gameService.getChallenges(
      type: GameType.minimalPairs,
      language: widget.language,
      difficulty: widget.difficulty,
      count: 10,
    );

    _session = GameSession(
      id: DateTime.now().millisecondsSinceEpoch.toString(),
      type: GameType.minimalPairs,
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

  Future<void> _playAudio() async {
    setState(() => _isPlayingAudio = true);
    // TODO: Play audio for _currentChallenge.targetWord
    await Future.delayed(const Duration(seconds: 2));
    setState(() => _isPlayingAudio = false);
  }

  void _selectAnswer(String answer) {
    if (_showingResult) return;

    setState(() => _selectedAnswer = answer);
    _challengeTimer.stop();
    _submitAnswer(answer);
  }

  void _submitAnswer(String answer) {
    final isCorrect = answer == _currentChallenge.correctAnswer;
    final timeSpent = _challengeTimer.elapsedMilliseconds;

    final points = _gameService.calculateScore(
      isCorrect: isCorrect,
      confidence:
          isCorrect ? 0.95 : 0.5, // High confidence for correct selection
      timeSpentMs: timeSpent,
      basePoints: _currentChallenge.points,
      streak: _session.streak,
    );

    final challengeResult = ChallengeResult(
      challengeId: _currentChallenge.id,
      userAnswer: answer,
      correctAnswer: _currentChallenge.correctAnswer,
      isCorrect: isCorrect,
      confidence: isCorrect ? 0.95 : 0.5,
      timeSpentMs: timeSpent,
      pointsEarned: points,
      timestamp: DateTime.now(),
    );

    setState(() {
      _currentResult = challengeResult;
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
  }

  void _nextChallenge() {
    setState(() {
      _currentChallengeIndex++;
      _showingResult = false;
      _selectedAnswer = null;
      _currentResult = null;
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
        builder: (context) => MinimalPairSummaryScreen(session: _session),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Minimal Pair Challenge'),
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
          _buildInstructionCard(),
          const SizedBox(height: 24),
          _buildAudioPlayer(),
          const SizedBox(height: 24),
          _buildOptionsGrid(),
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
          valueColor: const AlwaysStoppedAnimation<Color>(Colors.purple),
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

  Widget _buildInstructionCard() {
    return Card(
      elevation: 4,
      color: Colors.purple[50],
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          children: [
            const Icon(Icons.hearing, size: 48, color: Colors.purple),
            const SizedBox(height: 12),
            const Text(
              'Listen carefully and select the word you hear',
              style: TextStyle(fontSize: 18, fontWeight: FontWeight.w500),
              textAlign: TextAlign.center,
            ),
            if (_currentChallenge.hint != null) ...[
              const SizedBox(height: 12),
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: Colors.white,
                  borderRadius: BorderRadius.circular(8),
                ),
                child: Row(
                  children: [
                    const Icon(Icons.lightbulb_outline, color: Colors.amber),
                    const SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        _currentChallenge.hint!,
                        style: const TextStyle(fontSize: 14),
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

  Widget _buildAudioPlayer() {
    return Card(
      elevation: 4,
      child: Padding(
        padding: const EdgeInsets.all(24.0),
        child: Column(
          children: [
            GestureDetector(
              onTap: _isPlayingAudio ? null : _playAudio,
              child: Container(
                width: 100,
                height: 100,
                decoration: BoxDecoration(
                  shape: BoxShape.circle,
                  color: _isPlayingAudio ? Colors.purple[300] : Colors.purple,
                  boxShadow: _isPlayingAudio
                      ? [
                          BoxShadow(
                            color: Colors.purple.withOpacity(0.5),
                            spreadRadius: 10,
                            blurRadius: 20,
                          ),
                        ]
                      : [],
                ),
                child: Icon(
                  _isPlayingAudio ? Icons.volume_up : Icons.play_arrow,
                  size: 50,
                  color: Colors.white,
                ),
              ),
            ),
            const SizedBox(height: 16),
            Text(
              _isPlayingAudio ? 'Playing...' : 'Tap to play audio',
              style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w500),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildOptionsGrid() {
    return GridView.count(
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      crossAxisCount: 2,
      crossAxisSpacing: 16,
      mainAxisSpacing: 16,
      childAspectRatio: 1.5,
      children: _currentChallenge.options.map((option) {
        final isSelected = option == _selectedAnswer;
        final isCorrect = option == _currentChallenge.correctAnswer;
        final showResult = _showingResult;

        Color? backgroundColor;
        Color? borderColor;

        if (showResult) {
          if (isCorrect) {
            backgroundColor = Colors.green[50];
            borderColor = Colors.green;
          } else if (isSelected && !isCorrect) {
            backgroundColor = Colors.red[50];
            borderColor = Colors.red;
          }
        } else if (isSelected) {
          backgroundColor = Colors.blue[50];
          borderColor = Colors.blue;
        }

        return GestureDetector(
          onTap: () => _selectAnswer(option),
          child: Card(
            elevation: isSelected ? 8 : 2,
            color: backgroundColor ?? Colors.white,
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(12),
              side: BorderSide(
                color: borderColor ?? Colors.grey[300]!,
                width: borderColor != null ? 3 : 1,
              ),
            ),
            child: Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  if (showResult && isCorrect)
                    const Icon(Icons.check_circle,
                        color: Colors.green, size: 32),
                  if (showResult && isSelected && !isCorrect)
                    const Icon(Icons.cancel, color: Colors.red, size: 32),
                  const SizedBox(height: 8),
                  Text(
                    option,
                    style: const TextStyle(
                      fontSize: 32,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                ],
              ),
            ),
          ),
        );
      }).toList(),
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
              isCorrect ? 'Perfect!' : 'Not quite',
              style: TextStyle(
                fontSize: 24,
                fontWeight: FontWeight.bold,
                color: isCorrect ? Colors.green : Colors.red,
              ),
            ),
            const SizedBox(height: 8),
            if (!isCorrect) ...[
              Text(
                'You selected: ${result.userAnswer}',
                style: const TextStyle(fontSize: 16),
              ),
              Text(
                'Correct answer: ${result.correctAnswer}',
                style:
                    const TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
              ),
            ],
            const SizedBox(height: 16),
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceAround,
              children: [
                _buildStatChip('Points', '+${result.pointsEarned}'),
                _buildStatChip('Time',
                    '${(result.timeSpentMs / 1000).toStringAsFixed(1)}s'),
              ],
            ),
            const SizedBox(height: 16),
            ElevatedButton(
              onPressed: _nextChallenge,
              style: ElevatedButton.styleFrom(
                padding:
                    const EdgeInsets.symmetric(horizontal: 48, vertical: 16),
                backgroundColor: Colors.green,
              ),
              child:
                  const Text('Next Challenge', style: TextStyle(fontSize: 18)),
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

class MinimalPairSummaryScreen extends StatelessWidget {
  final GameSession session;

  const MinimalPairSummaryScreen({super.key, required this.session});

  @override
  Widget build(BuildContext context) {
    final accuracy = session.accuracy;
    final duration = session.duration;

    return Scaffold(
      appBar: AppBar(
        title: const Text('Challenge Complete!'),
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
              'Excellent Work!',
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
            Icon(icon, size: 32, color: Colors.purple),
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
