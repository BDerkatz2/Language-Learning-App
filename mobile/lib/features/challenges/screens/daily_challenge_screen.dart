import 'package:flutter/material.dart';
import '../../../core/network/api_endpoints.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';

class DailyChallengeScreen extends StatefulWidget {
  final String language;

  const DailyChallengeScreen({
    Key? key,
    required this.language,
  }) : super(key: key);

  @override
  State<DailyChallengeScreen> createState() => _DailyChallengeScreenState();
}

class _DailyChallengeScreenState extends State<DailyChallengeScreen> {
  bool _isLoading = true;
  Map<String, dynamic>? _challengeData;
  String? _error;
  int _currentExerciseIndex = 0;
  Map<int, dynamic> _answers = {};
  int? _score;

  @override
  void initState() {
    super.initState();
    _loadChallenge();
  }

  Future<void> _loadChallenge() async {
    setState(() {
      _isLoading = true;
      _error = null;
    });

    try {
      final response = await http.get(
        Uri.parse(
            '${ApiEndpoints.baseUrl}/content-gen/challenge/today?language=${widget.language}'),
        headers: {'Content-Type': 'application/json'},
      );

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        setState(() {
          _challengeData = data['data'];
          _isLoading = false;
        });
      } else {
        throw Exception('Failed to load challenge');
      }
    } catch (e) {
      setState(() {
        _error = e.toString();
        _isLoading = false;
      });
    }
  }

  void _submitAnswer(dynamic answer) {
    setState(() {
      _answers[_currentExerciseIndex] = answer;
    });
  }

  void _nextExercise() {
    final exercises = _challengeData?['exercises'] as List? ?? [];
    if (_currentExerciseIndex < exercises.length - 1) {
      setState(() => _currentExerciseIndex++);
    } else {
      _completeChallenge();
    }
  }

  void _completeChallenge() {
    final exercises = _challengeData?['exercises'] as List? ?? [];
    int correct = 0;

    for (int i = 0; i < exercises.length; i++) {
      final exercise = exercises[i];
      final userAnswer = _answers[i];
      final correctAnswer =
          exercise['correct_tone'] ?? exercise['correct_answer'];

      if (userAnswer == correctAnswer) {
        correct++;
      }
    }

    setState(() {
      _score = (correct / exercises.length * 100).round();
    });
  }

  @override
  Widget build(BuildContext context) {
    if (_isLoading) {
      return Scaffold(
        appBar: AppBar(title: const Text('Daily Challenge')),
        body: const Center(child: CircularProgressIndicator()),
      );
    }

    if (_error != null) {
      return Scaffold(
        appBar: AppBar(title: const Text('Daily Challenge')),
        body: Center(
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              const Icon(Icons.error_outline, size: 64, color: Colors.red),
              const SizedBox(height: 16),
              Text(_error!),
              const SizedBox(height: 16),
              ElevatedButton(
                onPressed: _loadChallenge,
                child: const Text('Retry'),
              ),
            ],
          ),
        ),
      );
    }

    if (_score != null) {
      return _buildResultsScreen();
    }

    return _buildChallengeScreen();
  }

  Widget _buildChallengeScreen() {
    final exercises = _challengeData?['exercises'] as List? ?? [];
    if (exercises.isEmpty) {
      return Scaffold(
        appBar: AppBar(title: const Text('Daily Challenge')),
        body: const Center(child: Text('No exercises available')),
      );
    }

    final exercise = exercises[_currentExerciseIndex];
    final progress = (_currentExerciseIndex + 1) / exercises.length;

    return Scaffold(
      appBar: AppBar(
        title: Text(_challengeData?['title'] ?? 'Daily Challenge'),
        bottom: PreferredSize(
          preferredSize: const Size.fromHeight(4),
          child: LinearProgressIndicator(value: progress),
        ),
      ),
      body: Column(
        children: [
          // Progress indicator
          Padding(
            padding: const EdgeInsets.all(16),
            child: Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Text(
                  'Question ${_currentExerciseIndex + 1} of ${exercises.length}',
                  style: TextStyle(
                    fontSize: 16,
                    color: Colors.grey[600],
                    fontWeight: FontWeight.w500,
                  ),
                ),
                Row(
                  children: [
                    const Icon(Icons.timer_outlined, size: 20),
                    const SizedBox(width: 4),
                    Text(
                      '${_challengeData?['estimated_time_minutes'] ?? 10} min',
                      style: TextStyle(color: Colors.grey[600]),
                    ),
                  ],
                ),
              ],
            ),
          ),

          Expanded(
            child: SingleChildScrollView(
              padding: const EdgeInsets.all(16),
              child: _buildExerciseCard(exercise),
            ),
          ),

          // Navigation buttons
          Container(
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              color: Colors.white,
              boxShadow: [
                BoxShadow(
                  color: Colors.black.withOpacity(0.05),
                  blurRadius: 10,
                  offset: const Offset(0, -5),
                ),
              ],
            ),
            child: SafeArea(
              child: Row(
                children: [
                  if (_currentExerciseIndex > 0)
                    Expanded(
                      child: OutlinedButton(
                        onPressed: () {
                          setState(() => _currentExerciseIndex--);
                        },
                        child: const Text('Previous'),
                      ),
                    ),
                  if (_currentExerciseIndex > 0) const SizedBox(width: 12),
                  Expanded(
                    flex: 2,
                    child: ElevatedButton(
                      onPressed: _answers.containsKey(_currentExerciseIndex)
                          ? _nextExercise
                          : null,
                      style: ElevatedButton.styleFrom(
                        padding: const EdgeInsets.symmetric(vertical: 16),
                      ),
                      child: Text(
                        _currentExerciseIndex < exercises.length - 1
                            ? 'Next'
                            : 'Complete',
                        style: const TextStyle(fontSize: 16),
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildExerciseCard(Map<String, dynamic> exercise) {
    final type = exercise['type'] as String;

    return Card(
      elevation: 2,
      child: Padding(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Exercise type badge
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
              decoration: BoxDecoration(
                color: _getTypeColor(type).withOpacity(0.1),
                borderRadius: BorderRadius.circular(20),
              ),
              child: Text(
                _getTypeLabel(type),
                style: TextStyle(
                  color: _getTypeColor(type),
                  fontWeight: FontWeight.w600,
                  fontSize: 12,
                ),
              ),
            ),
            const SizedBox(height: 20),

            // Word/Question
            if (exercise['word'] != null)
              Center(
                child: Text(
                  exercise['word'],
                  style: const TextStyle(
                    fontSize: 48,
                    fontWeight: FontWeight.bold,
                  ),
                ),
              ),
            const SizedBox(height: 24),

            // Options
            if (exercise['options'] != null)
              ..._buildOptions(exercise['options'] as List),

            // Explanation (if answered)
            if (_answers.containsKey(_currentExerciseIndex) &&
                exercise['explanation'] != null) ...[
              const SizedBox(height: 24),
              Container(
                padding: const EdgeInsets.all(16),
                decoration: BoxDecoration(
                  color: Colors.blue[50],
                  borderRadius: BorderRadius.circular(12),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Row(
                      children: [
                        Icon(Icons.lightbulb_outline, color: Colors.blue),
                        SizedBox(width: 8),
                        Text(
                          'Explanation',
                          style: TextStyle(
                            fontWeight: FontWeight.bold,
                            fontSize: 16,
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 8),
                    Text(exercise['explanation']),
                  ],
                ),
              ),
            ],

            // Cultural note
            if (exercise['cultural_note'] != null) ...[
              const SizedBox(height: 16),
              Container(
                padding: const EdgeInsets.all(16),
                decoration: BoxDecoration(
                  color: Colors.orange[50],
                  borderRadius: BorderRadius.circular(12),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Row(
                      children: [
                        Icon(Icons.public, color: Colors.orange),
                        SizedBox(width: 8),
                        Text(
                          'Cultural Note',
                          style: TextStyle(
                            fontWeight: FontWeight.bold,
                            fontSize: 14,
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 8),
                    Text(
                      exercise['cultural_note'],
                      style: const TextStyle(fontSize: 13),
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

  List<Widget> _buildOptions(List options) {
    return options.asMap().entries.map((entry) {
      final index = entry.key;
      final option = entry.value;
      final isSelected = _answers[_currentExerciseIndex] == option;

      return Padding(
        padding: const EdgeInsets.only(bottom: 12),
        child: InkWell(
          onTap: () => _submitAnswer(option),
          borderRadius: BorderRadius.circular(12),
          child: Container(
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              color: isSelected
                  ? Theme.of(context).primaryColor.withOpacity(0.1)
                  : Colors.grey[100],
              borderRadius: BorderRadius.circular(12),
              border: Border.all(
                color: isSelected
                    ? Theme.of(context).primaryColor
                    : Colors.transparent,
                width: 2,
              ),
            ),
            child: Row(
              children: [
                Container(
                  width: 32,
                  height: 32,
                  decoration: BoxDecoration(
                    color: isSelected
                        ? Theme.of(context).primaryColor
                        : Colors.grey[300],
                    shape: BoxShape.circle,
                  ),
                  child: Center(
                    child: Text(
                      String.fromCharCode(65 + index), // A, B, C, D
                      style: TextStyle(
                        color: isSelected ? Colors.white : Colors.grey[700],
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ),
                ),
                const SizedBox(width: 16),
                Expanded(
                  child: Text(
                    option.toString(),
                    style: TextStyle(
                      fontSize: 16,
                      fontWeight:
                          isSelected ? FontWeight.w600 : FontWeight.normal,
                    ),
                  ),
                ),
              ],
            ),
          ),
        ),
      );
    }).toList();
  }

  Widget _buildResultsScreen() {
    final exercises = _challengeData?['exercises'] as List? ?? [];
    final isPerfect = _score == 100;
    final isGood = _score! >= 80;

    return Scaffold(
      appBar: AppBar(title: const Text('Challenge Complete!')),
      body: Center(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(24),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              // Trophy icon
              Icon(
                isPerfect
                    ? Icons.emoji_events
                    : isGood
                        ? Icons.star
                        : Icons.thumb_up,
                size: 120,
                color: isPerfect
                    ? Colors.amber
                    : isGood
                        ? Colors.blue
                        : Colors.green,
              ),
              const SizedBox(height: 24),

              // Score
              Text(
                '$_score%',
                style: const TextStyle(
                  fontSize: 72,
                  fontWeight: FontWeight.bold,
                ),
              ),
              const SizedBox(height: 12),

              // Message
              Text(
                isPerfect
                    ? 'Perfect Score!'
                    : isGood
                        ? 'Great Job!'
                        : 'Keep Practicing!',
                style: const TextStyle(
                  fontSize: 28,
                  fontWeight: FontWeight.bold,
                ),
              ),
              const SizedBox(height: 8),
              Text(
                'You got ${_answers.length} out of ${exercises.length} correct',
                style: TextStyle(
                  fontSize: 18,
                  color: Colors.grey[600],
                ),
              ),
              const SizedBox(height: 48),

              // Buttons
              SizedBox(
                width: double.infinity,
                child: ElevatedButton(
                  onPressed: () => Navigator.pop(context),
                  style: ElevatedButton.styleFrom(
                    padding: const EdgeInsets.symmetric(vertical: 16),
                  ),
                  child: const Text(
                    'Back to Home',
                    style: TextStyle(fontSize: 16),
                  ),
                ),
              ),
              const SizedBox(height: 12),
              SizedBox(
                width: double.infinity,
                child: OutlinedButton(
                  onPressed: () {
                    setState(() {
                      _currentExerciseIndex = 0;
                      _answers.clear();
                      _score = null;
                    });
                  },
                  style: OutlinedButton.styleFrom(
                    padding: const EdgeInsets.symmetric(vertical: 16),
                  ),
                  child: const Text(
                    'Review Answers',
                    style: TextStyle(fontSize: 16),
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Color _getTypeColor(String type) {
    switch (type) {
      case 'tone_identification':
        return Colors.blue;
      case 'minimal_pair':
        return Colors.purple;
      case 'tone_production':
        return Colors.green;
      default:
        return Colors.grey;
    }
  }

  String _getTypeLabel(String type) {
    switch (type) {
      case 'tone_identification':
        return 'Tone Identification';
      case 'minimal_pair':
        return 'Minimal Pair';
      case 'tone_production':
        return 'Tone Production';
      default:
        return type;
    }
  }
}
