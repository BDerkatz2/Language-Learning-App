import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'dart:async';

// Games state
final currentGameProvider = StateProvider<String?>((ref) => null);

// Games and challenges screen
class GamesAndChallengesScreen extends ConsumerWidget {
  const GamesAndChallengesScreen({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final currentGame = ref.watch(currentGameProvider);

    if (currentGame != null) {
      switch (currentGame) {
        case 'speed_quiz':
          return const SpeedQuizGame();
        case 'vocab_match':
          return const VocabMatchGame();
        case 'translation_race':
          return const TranslationRaceGame();
        default:
          return const GamesMenuScreen();
      }
    }

    return const GamesMenuScreen();
  }
}

// Games menu screen
class GamesMenuScreen extends ConsumerWidget {
  const GamesMenuScreen({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Games & Challenges'),
      ),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(16.0),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Daily challenge
              Card(
                elevation: 4,
                color: Colors.orange.shade50,
                child: Padding(
                  padding: const EdgeInsets.all(20.0),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          Container(
                            padding: const EdgeInsets.all(12),
                            decoration: BoxDecoration(
                              color: Colors.orange,
                              borderRadius: BorderRadius.circular(12),
                            ),
                            child: const Icon(
                              Icons.emoji_events,
                              color: Colors.white,
                              size: 32,
                            ),
                          ),
                          const SizedBox(width: 16),
                          const Expanded(
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text(
                                  'Daily Challenge',
                                  style: TextStyle(
                                    fontSize: 20,
                                    fontWeight: FontWeight.bold,
                                  ),
                                ),
                                Text(
                                  'Complete to earn 50 XP!',
                                  style: TextStyle(
                                    color: Colors.grey,
                                  ),
                                ),
                              ],
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 16),
                      const Text(
                        '🎯 Translate 10 phrases in under 2 minutes',
                        style: TextStyle(fontSize: 16),
                      ),
                      const SizedBox(height: 16),
                      SizedBox(
                        width: double.infinity,
                        child: ElevatedButton(
                          onPressed: () {
                            ref.read(currentGameProvider.notifier).state =
                                'translation_race';
                          },
                          style: ElevatedButton.styleFrom(
                            backgroundColor: Colors.orange,
                            foregroundColor: Colors.white,
                          ),
                          child: const Text(
                            'Start Challenge',
                            style: TextStyle(
                                fontSize: 16, fontWeight: FontWeight.w600),
                          ),
                        ),
                      ),
                    ],
                  ),
                ),
              ),
              const SizedBox(height: 24),

              // Games section
              const Text(
                'Quick Games',
                style: TextStyle(
                  fontSize: 22,
                  fontWeight: FontWeight.bold,
                ),
              ),
              const SizedBox(height: 16),

              // Game cards
              _buildGameCard(
                context,
                ref,
                'Speed Quiz',
                'Answer as many questions as you can in 60 seconds',
                Icons.speed,
                Colors.blue,
                'speed_quiz',
                difficulty: 'Easy',
              ),
              const SizedBox(height: 12),
              _buildGameCard(
                context,
                ref,
                'Vocab Match',
                'Match words with their translations',
                Icons.extension,
                Colors.green,
                'vocab_match',
                difficulty: 'Medium',
              ),
              const SizedBox(height: 12),
              _buildGameCard(
                context,
                ref,
                'Translation Race',
                'Translate phrases as fast as you can',
                Icons.flash_on,
                Colors.purple,
                'translation_race',
                difficulty: 'Hard',
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildGameCard(
    BuildContext context,
    WidgetRef ref,
    String title,
    String description,
    IconData icon,
    Color color,
    String gameId, {
    required String difficulty,
  }) {
    return Card(
      elevation: 2,
      child: InkWell(
        onTap: () {
          ref.read(currentGameProvider.notifier).state = gameId;
        },
        borderRadius: BorderRadius.circular(12),
        child: Padding(
          padding: const EdgeInsets.all(16.0),
          child: Row(
            children: [
              Container(
                padding: const EdgeInsets.all(16),
                decoration: BoxDecoration(
                  color: color.withOpacity(0.2),
                  borderRadius: BorderRadius.circular(12),
                ),
                child: Icon(icon, color: color, size: 32),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      title,
                      style: const TextStyle(
                        fontSize: 18,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                    const SizedBox(height: 4),
                    Text(
                      description,
                      style: TextStyle(
                        fontSize: 14,
                        color: Colors.grey[600],
                      ),
                    ),
                    const SizedBox(height: 8),
                    Container(
                      padding: const EdgeInsets.symmetric(
                          horizontal: 8, vertical: 4),
                      decoration: BoxDecoration(
                        color: color.withOpacity(0.2),
                        borderRadius: BorderRadius.circular(8),
                      ),
                      child: Text(
                        difficulty,
                        style: TextStyle(
                          fontSize: 12,
                          color: color,
                          fontWeight: FontWeight.w600,
                        ),
                      ),
                    ),
                  ],
                ),
              ),
              Icon(Icons.arrow_forward_ios, color: Colors.grey[400], size: 20),
            ],
          ),
        ),
      ),
    );
  }
}

// Speed Quiz Game
class SpeedQuizGame extends ConsumerStatefulWidget {
  const SpeedQuizGame({Key? key}) : super(key: key);

  @override
  ConsumerState<SpeedQuizGame> createState() => _SpeedQuizGameState();
}

class _SpeedQuizGameState extends ConsumerState<SpeedQuizGame> {
  int _timeLeft = 60;
  int _score = 0;
  int _questionIndex = 0;
  Timer? _timer;
  bool _gameStarted = false;
  bool _gameEnded = false;

  final List<QuizQuestion> _questions = [
    QuizQuestion('What is "hello" in Spanish?',
        ['Hola', 'Adiós', 'Gracias', 'Por favor'], 0),
    QuizQuestion('What is "thank you" in Spanish?',
        ['Hola', 'Adiós', 'Gracias', 'Buenos días'], 2),
    QuizQuestion('What is "goodbye" in Spanish?',
        ['Hola', 'Adiós', 'Gracias', 'Por favor'], 1),
    QuizQuestion('What is "please" in Spanish?',
        ['Hola', 'Adiós', 'Sí', 'Por favor'], 3),
    QuizQuestion(
        'What is "yes" in Spanish?', ['No', 'Sí', 'Tal vez', 'Quizás'], 1),
  ];

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }

  void _startGame() {
    setState(() {
      _gameStarted = true;
      _timeLeft = 60;
      _score = 0;
      _questionIndex = 0;
    });

    _timer = Timer.periodic(const Duration(seconds: 1), (timer) {
      if (_timeLeft > 0) {
        setState(() => _timeLeft--);
      } else {
        _endGame();
      }
    });
  }

  void _endGame() {
    _timer?.cancel();
    setState(() => _gameEnded = true);
  }

  void _answerQuestion(int selectedIndex) {
    if (_questionIndex >= _questions.length) return;

    if (selectedIndex == _questions[_questionIndex].correctIndex) {
      setState(() => _score += 10);
    }

    if (_questionIndex < _questions.length - 1) {
      setState(() => _questionIndex++);
    } else {
      _endGame();
    }
  }

  void _exitGame() {
    ref.read(currentGameProvider.notifier).state = null;
  }

  @override
  Widget build(BuildContext context) {
    if (_gameEnded) {
      return _buildResultScreen();
    }

    if (!_gameStarted) {
      return _buildStartScreen();
    }

    final question = _questions[_questionIndex];

    return Scaffold(
      appBar: AppBar(
        title: const Text('Speed Quiz'),
        leading: IconButton(
          icon: const Icon(Icons.close),
          onPressed: _exitGame,
        ),
      ),
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(24.0),
          child: Column(
            children: [
              // Timer and score
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Container(
                    padding: const EdgeInsets.symmetric(
                        horizontal: 20, vertical: 12),
                    decoration: BoxDecoration(
                      color: _timeLeft <= 10 ? Colors.red : Colors.blue,
                      borderRadius: BorderRadius.circular(20),
                    ),
                    child: Row(
                      children: [
                        const Icon(Icons.timer, color: Colors.white, size: 20),
                        const SizedBox(width: 8),
                        Text(
                          '$_timeLeft s',
                          style: const TextStyle(
                            color: Colors.white,
                            fontSize: 18,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                      ],
                    ),
                  ),
                  Container(
                    padding: const EdgeInsets.symmetric(
                        horizontal: 20, vertical: 12),
                    decoration: BoxDecoration(
                      color: Colors.green,
                      borderRadius: BorderRadius.circular(20),
                    ),
                    child: Row(
                      children: [
                        const Icon(Icons.star, color: Colors.white, size: 20),
                        const SizedBox(width: 8),
                        Text(
                          '$_score',
                          style: const TextStyle(
                            color: Colors.white,
                            fontSize: 18,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 32),

              // Question
              Card(
                elevation: 4,
                child: Padding(
                  padding: const EdgeInsets.all(24.0),
                  child: Text(
                    question.question,
                    style: const TextStyle(
                      fontSize: 22,
                      fontWeight: FontWeight.bold,
                    ),
                    textAlign: TextAlign.center,
                  ),
                ),
              ),
              const SizedBox(height: 32),

              // Answer options
              Expanded(
                child: GridView.count(
                  crossAxisCount: 2,
                  crossAxisSpacing: 12,
                  mainAxisSpacing: 12,
                  children: List.generate(
                    question.options.length,
                    (index) =>
                        _buildAnswerButton(question.options[index], index),
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildAnswerButton(String text, int index) {
    return ElevatedButton(
      onPressed: () => _answerQuestion(index),
      style: ElevatedButton.styleFrom(
        backgroundColor: Colors.blue,
        foregroundColor: Colors.white,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(16),
        ),
      ),
      child: Text(
        text,
        style: const TextStyle(
          fontSize: 18,
          fontWeight: FontWeight.bold,
        ),
        textAlign: TextAlign.center,
      ),
    );
  }

  Widget _buildStartScreen() {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Speed Quiz'),
        leading: IconButton(
          icon: const Icon(Icons.close),
          onPressed: _exitGame,
        ),
      ),
      body: Center(
        child: Padding(
          padding: const EdgeInsets.all(32.0),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              const Icon(Icons.speed, size: 100, color: Colors.blue),
              const SizedBox(height: 24),
              const Text(
                'Speed Quiz',
                style: TextStyle(
                  fontSize: 32,
                  fontWeight: FontWeight.bold,
                ),
              ),
              const SizedBox(height: 16),
              Text(
                'Answer as many questions as you can in 60 seconds!',
                style: TextStyle(
                  fontSize: 16,
                  color: Colors.grey[600],
                ),
                textAlign: TextAlign.center,
              ),
              const SizedBox(height: 48),
              SizedBox(
                width: double.infinity,
                height: 56,
                child: ElevatedButton(
                  onPressed: _startGame,
                  style: ElevatedButton.styleFrom(
                    backgroundColor: Colors.blue,
                    foregroundColor: Colors.white,
                  ),
                  child: const Text(
                    'Start Game',
                    style: TextStyle(fontSize: 18, fontWeight: FontWeight.w600),
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildResultScreen() {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Results'),
      ),
      body: Center(
        child: Padding(
          padding: const EdgeInsets.all(32.0),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              const Icon(Icons.emoji_events, size: 100, color: Colors.amber),
              const SizedBox(height: 24),
              const Text(
                'Game Over!',
                style: TextStyle(
                  fontSize: 32,
                  fontWeight: FontWeight.bold,
                ),
              ),
              const SizedBox(height: 16),
              Text(
                'Final Score',
                style: TextStyle(
                  fontSize: 16,
                  color: Colors.grey[600],
                ),
              ),
              const SizedBox(height: 8),
              Text(
                '$_score',
                style: const TextStyle(
                  fontSize: 64,
                  fontWeight: FontWeight.bold,
                  color: Colors.blue,
                ),
              ),
              const SizedBox(height: 48),
              SizedBox(
                width: double.infinity,
                height: 56,
                child: ElevatedButton.icon(
                  onPressed: () {
                    setState(() {
                      _gameEnded = false;
                      _gameStarted = false;
                    });
                  },
                  icon: const Icon(Icons.replay),
                  label: const Text(
                    'Play Again',
                    style: TextStyle(fontSize: 18, fontWeight: FontWeight.w600),
                  ),
                  style: ElevatedButton.styleFrom(
                    backgroundColor: Colors.blue,
                    foregroundColor: Colors.white,
                  ),
                ),
              ),
              const SizedBox(height: 16),
              SizedBox(
                width: double.infinity,
                height: 56,
                child: OutlinedButton.icon(
                  onPressed: _exitGame,
                  icon: const Icon(Icons.home),
                  label: const Text(
                    'Back to Games',
                    style: TextStyle(fontSize: 18, fontWeight: FontWeight.w600),
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

// Placeholder games (simplified versions)
class VocabMatchGame extends ConsumerWidget {
  const VocabMatchGame({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Vocab Match'),
        leading: IconButton(
          icon: const Icon(Icons.close),
          onPressed: () => ref.read(currentGameProvider.notifier).state = null,
        ),
      ),
      body: const Center(
        child: Text('Vocab Match Game - Coming Soon!',
            style: TextStyle(fontSize: 20)),
      ),
    );
  }
}

class TranslationRaceGame extends ConsumerWidget {
  const TranslationRaceGame({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Translation Race'),
        leading: IconButton(
          icon: const Icon(Icons.close),
          onPressed: () => ref.read(currentGameProvider.notifier).state = null,
        ),
      ),
      body: const Center(
        child: Text('Translation Race Game - Coming Soon!',
            style: TextStyle(fontSize: 20)),
      ),
    );
  }
}

// Models
class QuizQuestion {
  final String question;
  final List<String> options;
  final int correctIndex;

  QuizQuestion(this.question, this.options, this.correctIndex);
}
