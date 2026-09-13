import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:just_audio/just_audio.dart';

// Listening practice state
enum ListeningState { idle, playing, paused, completed }

class ListeningPracticeNotifier extends StateNotifier<ListeningState> {
  ListeningPracticeNotifier() : super(ListeningState.idle);

  void setPlaying() => state = ListeningState.playing;
  void setPaused() => state = ListeningState.paused;
  void setCompleted() => state = ListeningState.completed;
  void reset() => state = ListeningState.idle;
}

final listeningPracticeProvider =
    StateNotifierProvider<ListeningPracticeNotifier, ListeningState>((ref) {
  return ListeningPracticeNotifier();
});

// Listening practice screen
class ListeningPracticeScreen extends ConsumerStatefulWidget {
  const ListeningPracticeScreen({Key? key}) : super(key: key);

  @override
  ConsumerState<ListeningPracticeScreen> createState() =>
      _ListeningPracticeScreenState();
}

class _ListeningPracticeScreenState
    extends ConsumerState<ListeningPracticeScreen> {
  final AudioPlayer _audioPlayer = AudioPlayer();

  // Current exercise
  int _currentExerciseIndex = 0;
  String? _selectedAnswer;
  bool _isAnswerChecked = false;
  int _correctAnswers = 0;

  // Practice exercises (mock data)
  final List<ListeningExercise> _exercises = [
    ListeningExercise(
      id: 1,
      language: 'Spanish',
      audioText: '¿Cómo estás? Estoy muy bien, gracias.',
      translation: 'How are you? I am very well, thank you.',
      question: 'How does the speaker feel?',
      options: [
        'Very well',
        'Tired',
        'Sick',
        'Hungry',
      ],
      correctAnswer: 'Very well',
      difficulty: 'Beginner',
      audioUrl: null, // TODO: Add real audio URL
    ),
    ListeningExercise(
      id: 2,
      language: 'Spanish',
      audioText: 'Me gusta mucho el café por la mañana.',
      translation: 'I really like coffee in the morning.',
      question: 'What does the speaker like?',
      options: [
        'Tea',
        'Coffee',
        'Juice',
        'Water',
      ],
      correctAnswer: 'Coffee',
      difficulty: 'Beginner',
      audioUrl: null,
    ),
    ListeningExercise(
      id: 3,
      language: 'Spanish',
      audioText: 'Voy al supermercado a comprar frutas y verduras.',
      translation:
          'I am going to the supermarket to buy fruits and vegetables.',
      question: 'Where is the speaker going?',
      options: [
        'Restaurant',
        'Supermarket',
        'Park',
        'School',
      ],
      correctAnswer: 'Supermarket',
      difficulty: 'Beginner',
      audioUrl: null,
    ),
  ];

  ListeningExercise get _currentExercise => _exercises[_currentExerciseIndex];
  bool get _isLastExercise => _currentExerciseIndex == _exercises.length - 1;

  @override
  void dispose() {
    _audioPlayer.dispose();
    super.dispose();
  }

  Future<void> _playAudio() async {
    try {
      // TODO: Load and play actual audio file
      // For now, just simulate playback
      ref.read(listeningPracticeProvider.notifier).setPlaying();

      // Simulate audio duration
      await Future.delayed(const Duration(seconds: 3));

      if (mounted) {
        ref.read(listeningPracticeProvider.notifier).setPaused();
      }
    } catch (e) {
      debugPrint('Error playing audio: $e');
    }
  }

  void _selectAnswer(String answer) {
    if (!_isAnswerChecked) {
      setState(() {
        _selectedAnswer = answer;
      });
    }
  }

  void _checkAnswer() {
    if (_selectedAnswer == null) return;

    setState(() {
      _isAnswerChecked = true;
      if (_selectedAnswer == _currentExercise.correctAnswer) {
        _correctAnswers++;
      }
    });
  }

  void _nextExercise() {
    if (_isLastExercise) {
      ref.read(listeningPracticeProvider.notifier).setCompleted();
    } else {
      setState(() {
        _currentExerciseIndex++;
        _selectedAnswer = null;
        _isAnswerChecked = false;
      });
      ref.read(listeningPracticeProvider.notifier).reset();
    }
  }

  void _resetPractice() {
    setState(() {
      _currentExerciseIndex = 0;
      _selectedAnswer = null;
      _isAnswerChecked = false;
      _correctAnswers = 0;
    });
    ref.read(listeningPracticeProvider.notifier).reset();
  }

  @override
  Widget build(BuildContext context) {
    final listeningState = ref.watch(listeningPracticeProvider);

    if (listeningState == ListeningState.completed) {
      return _buildResultsScreen();
    }

    return Scaffold(
      appBar: AppBar(
        title: const Text('Listening Practice'),
        actions: [
          Padding(
            padding: const EdgeInsets.only(right: 16.0),
            child: Center(
              child: Text(
                '${_currentExerciseIndex + 1}/${_exercises.length}',
                style: const TextStyle(
                  fontSize: 16,
                  fontWeight: FontWeight.w600,
                ),
              ),
            ),
          ),
        ],
      ),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(24.0),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              // Language and difficulty
              Row(
                children: [
                  Container(
                    padding:
                        const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                    decoration: BoxDecoration(
                      color: Colors.purple.withOpacity(0.1),
                      borderRadius: BorderRadius.circular(20),
                    ),
                    child: Row(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        const Icon(Icons.language,
                            size: 16, color: Colors.purple),
                        const SizedBox(width: 8),
                        Text(
                          _currentExercise.language,
                          style: const TextStyle(
                            color: Colors.purple,
                            fontWeight: FontWeight.w600,
                          ),
                        ),
                      ],
                    ),
                  ),
                  const SizedBox(width: 12),
                  Container(
                    padding:
                        const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                    decoration: BoxDecoration(
                      color: Colors.orange.withOpacity(0.1),
                      borderRadius: BorderRadius.circular(20),
                    ),
                    child: Text(
                      _currentExercise.difficulty,
                      style: const TextStyle(
                        color: Colors.orange,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 32),

              // Audio player card
              Card(
                elevation: 4,
                child: Padding(
                  padding: const EdgeInsets.all(32.0),
                  child: Column(
                    children: [
                      Icon(
                        Icons.headphones,
                        size: 80,
                        color: Colors.purple.withOpacity(0.7),
                      ),
                      const SizedBox(height: 24),
                      const Text(
                        'Listen to the audio',
                        style: TextStyle(
                          fontSize: 18,
                          fontWeight: FontWeight.w600,
                        ),
                      ),
                      const SizedBox(height: 8),
                      Text(
                        'You can play it multiple times',
                        style: TextStyle(
                          fontSize: 14,
                          color: Colors.grey[600],
                        ),
                      ),
                      const SizedBox(height: 32),

                      // Play button
                      GestureDetector(
                        onTap: listeningState == ListeningState.playing
                            ? null
                            : _playAudio,
                        child: Container(
                          width: 80,
                          height: 80,
                          decoration: BoxDecoration(
                            shape: BoxShape.circle,
                            color: listeningState == ListeningState.playing
                                ? Colors.purple.withOpacity(0.5)
                                : Colors.purple,
                            boxShadow: [
                              BoxShadow(
                                color: Colors.purple.withOpacity(0.3),
                                blurRadius: 20,
                                spreadRadius: 5,
                              ),
                            ],
                          ),
                          child: Icon(
                            listeningState == ListeningState.playing
                                ? Icons.pause
                                : Icons.play_arrow,
                            size: 40,
                            color: Colors.white,
                          ),
                        ),
                      ),
                    ],
                  ),
                ),
              ),
              const SizedBox(height: 32),

              // Question
              Card(
                child: Padding(
                  padding: const EdgeInsets.all(20.0),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Row(
                        children: [
                          Icon(Icons.help_outline, color: Colors.purple),
                          SizedBox(width: 8),
                          Text(
                            'Question',
                            style: TextStyle(
                              fontSize: 16,
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 12),
                      Text(
                        _currentExercise.question,
                        style: const TextStyle(
                          fontSize: 18,
                          fontWeight: FontWeight.w500,
                        ),
                      ),
                    ],
                  ),
                ),
              ),
              const SizedBox(height: 24),

              // Answer options
              ..._currentExercise.options
                  .map((option) => _buildAnswerOption(option))
                  .toList(),

              if (_isAnswerChecked) ...[
                const SizedBox(height: 24),
                _buildFeedback(),
                const SizedBox(height: 24),

                // Show translation after answering
                Card(
                  color: Colors.blue.withOpacity(0.1),
                  child: Padding(
                    padding: const EdgeInsets.all(16.0),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const Row(
                          children: [
                            Icon(Icons.translate, size: 20, color: Colors.blue),
                            SizedBox(width: 8),
                            Text(
                              'Translation',
                              style: TextStyle(
                                fontWeight: FontWeight.bold,
                                fontSize: 14,
                              ),
                            ),
                          ],
                        ),
                        const SizedBox(height: 8),
                        Text(
                          _currentExercise.audioText,
                          style: const TextStyle(
                            fontSize: 16,
                            fontWeight: FontWeight.w600,
                          ),
                        ),
                        const SizedBox(height: 4),
                        Text(
                          _currentExercise.translation,
                          style: TextStyle(
                            fontSize: 14,
                            color: Colors.grey[700],
                          ),
                        ),
                      ],
                    ),
                  ),
                ),
                const SizedBox(height: 24),

                // Next button
                SizedBox(
                  height: 56,
                  child: ElevatedButton.icon(
                    onPressed: _nextExercise,
                    icon: Icon(
                        _isLastExercise ? Icons.check : Icons.arrow_forward),
                    label: Text(
                      _isLastExercise ? 'Finish' : 'Next Exercise',
                      style: const TextStyle(
                          fontSize: 18, fontWeight: FontWeight.w600),
                    ),
                    style: ElevatedButton.styleFrom(
                      backgroundColor: Colors.purple,
                      foregroundColor: Colors.white,
                    ),
                  ),
                ),
              ],

              if (!_isAnswerChecked && _selectedAnswer != null) ...[
                const SizedBox(height: 24),
                SizedBox(
                  height: 56,
                  child: ElevatedButton.icon(
                    onPressed: _checkAnswer,
                    icon: const Icon(Icons.check_circle),
                    label: const Text(
                      'Check Answer',
                      style:
                          TextStyle(fontSize: 18, fontWeight: FontWeight.w600),
                    ),
                    style: ElevatedButton.styleFrom(
                      backgroundColor: Colors.purple,
                      foregroundColor: Colors.white,
                    ),
                  ),
                ),
              ],
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildAnswerOption(String option) {
    final isSelected = _selectedAnswer == option;
    final isCorrect = option == _currentExercise.correctAnswer;

    Color borderColor = Colors.grey.shade300;
    Color backgroundColor = Colors.white;
    IconData? icon;

    if (_isAnswerChecked) {
      if (isCorrect) {
        borderColor = Colors.green;
        backgroundColor = Colors.green.withOpacity(0.1);
        icon = Icons.check_circle;
      } else if (isSelected && !isCorrect) {
        borderColor = Colors.red;
        backgroundColor = Colors.red.withOpacity(0.1);
        icon = Icons.cancel;
      }
    } else if (isSelected) {
      borderColor = Colors.purple;
      backgroundColor = Colors.purple.withOpacity(0.1);
    }

    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      child: InkWell(
        onTap: () => _selectAnswer(option),
        borderRadius: BorderRadius.circular(12),
        child: Container(
          padding: const EdgeInsets.all(16),
          decoration: BoxDecoration(
            color: backgroundColor,
            border: Border.all(color: borderColor, width: 2),
            borderRadius: BorderRadius.circular(12),
          ),
          child: Row(
            children: [
              Expanded(
                child: Text(
                  option,
                  style: TextStyle(
                    fontSize: 16,
                    fontWeight:
                        isSelected ? FontWeight.w600 : FontWeight.normal,
                  ),
                ),
              ),
              if (icon != null)
                Icon(
                  icon,
                  color: isCorrect ? Colors.green : Colors.red,
                ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildFeedback() {
    final isCorrect = _selectedAnswer == _currentExercise.correctAnswer;

    return Card(
      color: isCorrect
          ? Colors.green.withOpacity(0.1)
          : Colors.red.withOpacity(0.1),
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Row(
          children: [
            Icon(
              isCorrect ? Icons.check_circle : Icons.cancel,
              color: isCorrect ? Colors.green : Colors.red,
              size: 32,
            ),
            const SizedBox(width: 16),
            Expanded(
              child: Text(
                isCorrect
                    ? 'Correct! Well done! 🎉'
                    : 'Not quite. The correct answer is: ${_currentExercise.correctAnswer}',
                style: TextStyle(
                  fontSize: 16,
                  fontWeight: FontWeight.w600,
                  color:
                      isCorrect ? Colors.green.shade800 : Colors.red.shade800,
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildResultsScreen() {
    final percentage = (_correctAnswers / _exercises.length * 100).toInt();
    final passed = percentage >= 70;

    return Scaffold(
      appBar: AppBar(
        title: const Text('Results'),
      ),
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(24.0),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Icon(
                passed ? Icons.emoji_events : Icons.refresh,
                size: 100,
                color: passed ? Colors.amber : Colors.blue,
              ),
              const SizedBox(height: 24),
              Text(
                passed ? 'Great Job!' : 'Keep Practicing!',
                style: const TextStyle(
                  fontSize: 32,
                  fontWeight: FontWeight.bold,
                ),
              ),
              const SizedBox(height: 16),
              Text(
                'You got $_correctAnswers out of ${_exercises.length} correct',
                style: TextStyle(
                  fontSize: 18,
                  color: Colors.grey[600],
                ),
              ),
              const SizedBox(height: 32),

              // Score card
              Card(
                elevation: 4,
                child: Padding(
                  padding: const EdgeInsets.all(32.0),
                  child: Column(
                    children: [
                      Text(
                        '$percentage%',
                        style: TextStyle(
                          fontSize: 64,
                          fontWeight: FontWeight.bold,
                          color: passed ? Colors.green : Colors.orange,
                        ),
                      ),
                      const Text(
                        'Score',
                        style: TextStyle(
                          fontSize: 18,
                          color: Colors.grey,
                        ),
                      ),
                    ],
                  ),
                ),
              ),
              const SizedBox(height: 48),

              // Buttons
              SizedBox(
                width: double.infinity,
                height: 56,
                child: ElevatedButton.icon(
                  onPressed: _resetPractice,
                  icon: const Icon(Icons.replay),
                  label: const Text(
                    'Practice Again',
                    style: TextStyle(fontSize: 18, fontWeight: FontWeight.w600),
                  ),
                  style: ElevatedButton.styleFrom(
                    backgroundColor: Colors.purple,
                    foregroundColor: Colors.white,
                  ),
                ),
              ),
              const SizedBox(height: 16),
              SizedBox(
                width: double.infinity,
                height: 56,
                child: OutlinedButton.icon(
                  onPressed: () => Navigator.of(context).pop(),
                  icon: const Icon(Icons.home),
                  label: const Text(
                    'Back to Practice',
                    style: TextStyle(fontSize: 18, fontWeight: FontWeight.w600),
                  ),
                  style: OutlinedButton.styleFrom(
                    foregroundColor: Colors.purple,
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

// Models
class ListeningExercise {
  final int id;
  final String language;
  final String audioText;
  final String translation;
  final String question;
  final List<String> options;
  final String correctAnswer;
  final String difficulty;
  final String? audioUrl;

  ListeningExercise({
    required this.id,
    required this.language,
    required this.audioText,
    required this.translation,
    required this.question,
    required this.options,
    required this.correctAnswer,
    required this.difficulty,
    this.audioUrl,
  });
}
