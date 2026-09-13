import 'package:flutter/material.dart';

class ToneFeedbackDisplay extends StatelessWidget {
  final Map<String, dynamic> analysis;
  final String targetPhrase;
  final VoidCallback? onRetry;

  const ToneFeedbackDisplay({
    Key? key,
    required this.analysis,
    required this.targetPhrase,
    this.onRetry,
  }) : super(key: key);

  @override
  Widget build(BuildContext context) {
    final overallScore = (analysis['overall_score'] ?? 0.0) as double;
    final toneMatches = analysis['tone_matches'] as List<dynamic>? ?? [];
    final pitchAnalysis =
        analysis['pitch_analysis'] as Map<String, dynamic>? ?? {};
    final suggestions = analysis['suggestions'] as List<dynamic>? ?? [];

    return Card(
      elevation: 4,
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            _buildScoreHeader(overallScore),
            const SizedBox(height: 24),
            _buildToneMatchesList(toneMatches),
            const SizedBox(height: 24),
            _buildPitchAnalysis(pitchAnalysis),
            const SizedBox(height: 24),
            _buildSuggestions(suggestions),
          ],
        ),
      ),
    );
  }

  Widget _buildScoreHeader(double score) {
    Color scoreColor;
    String scoreText;
    IconData scoreIcon;

    if (score >= 90) {
      scoreColor = Colors.green;
      scoreText = 'Excellent!';
      scoreIcon = Icons.star;
    } else if (score >= 75) {
      scoreColor = Colors.lightGreen;
      scoreText = 'Good Job!';
      scoreIcon = Icons.thumb_up;
    } else if (score >= 60) {
      scoreColor = Colors.orange;
      scoreText = 'Keep Practicing';
      scoreIcon = Icons.trending_up;
    } else {
      scoreColor = Colors.red;
      scoreText = 'Try Again';
      scoreIcon = Icons.refresh;
    }

    return Column(
      children: [
        Row(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(scoreIcon, size: 32, color: scoreColor),
            const SizedBox(width: 12),
            Text(
              scoreText,
              style: TextStyle(
                fontSize: 24,
                fontWeight: FontWeight.bold,
                color: scoreColor,
              ),
            ),
          ],
        ),
        const SizedBox(height: 16),
        Stack(
          alignment: Alignment.center,
          children: [
            SizedBox(
              height: 120,
              width: 120,
              child: CircularProgressIndicator(
                value: score / 100,
                strokeWidth: 12,
                backgroundColor: Colors.grey[200],
                color: scoreColor,
              ),
            ),
            Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                Text(
                  '${score.toStringAsFixed(1)}%',
                  style: TextStyle(
                    fontSize: 28,
                    fontWeight: FontWeight.bold,
                    color: scoreColor,
                  ),
                ),
                const Text(
                  'Accuracy',
                  style: TextStyle(
                    fontSize: 14,
                    color: Colors.grey,
                  ),
                ),
              ],
            ),
          ],
        ),
      ],
    );
  }

  Widget _buildToneMatchesList(List<dynamic> toneMatches) {
    if (toneMatches.isEmpty) {
      return const SizedBox.shrink();
    }

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text(
          'Tone Analysis',
          style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
        ),
        const SizedBox(height: 12),
        ...toneMatches.map((match) => _buildToneMatchCard(match)).toList(),
      ],
    );
  }

  Widget _buildToneMatchCard(dynamic match) {
    final syllable = match['syllable'] ?? '';
    final expectedTone = match['expected_tone'] ?? 0;
    final detectedTone = match['detected_tone'] ?? 0;
    final accuracy = (match['accuracy'] ?? 0.0) as double;
    final isCorrect = match['is_correct'] ?? false;

    return Card(
      margin: const EdgeInsets.only(bottom: 8),
      color: isCorrect ? Colors.green[50] : Colors.orange[50],
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Row(
          children: [
            Icon(
              isCorrect ? Icons.check_circle : Icons.info_outline,
              color: isCorrect ? Colors.green : Colors.orange,
            ),
            const SizedBox(width: 12),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    syllable,
                    style: const TextStyle(
                      fontSize: 20,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    'Expected: Tone $expectedTone | Detected: Tone $detectedTone',
                    style: const TextStyle(fontSize: 12),
                  ),
                ],
              ),
            ),
            Column(
              crossAxisAlignment: CrossAxisAlignment.end,
              children: [
                Text(
                  '${accuracy.toStringAsFixed(0)}%',
                  style: TextStyle(
                    fontSize: 18,
                    fontWeight: FontWeight.bold,
                    color: isCorrect ? Colors.green : Colors.orange,
                  ),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildPitchAnalysis(Map<String, dynamic> pitchAnalysis) {
    if (pitchAnalysis.isEmpty) {
      return const SizedBox.shrink();
    }

    final avgPitch = pitchAnalysis['average_pitch'] ?? 0.0;
    final minPitch = pitchAnalysis['min_pitch'] ?? 0.0;
    final maxPitch = pitchAnalysis['max_pitch'] ?? 0.0;
    final pitchRange = pitchAnalysis['pitch_range'] ?? 0.0;

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text(
          'Pitch Analysis',
          style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
        ),
        const SizedBox(height: 12),
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceAround,
          children: [
            _buildPitchStat('Avg', avgPitch, Icons.show_chart),
            _buildPitchStat('Min', minPitch, Icons.arrow_downward),
            _buildPitchStat('Max', maxPitch, Icons.arrow_upward),
            _buildPitchStat('Range', pitchRange, Icons.swap_vert),
          ],
        ),
      ],
    );
  }

  Widget _buildPitchStat(String label, double value, IconData icon) {
    return Column(
      children: [
        Icon(icon, color: Colors.blue),
        const SizedBox(height: 4),
        Text(
          label,
          style: const TextStyle(fontSize: 12, color: Colors.grey),
        ),
        Text(
          '${value.toStringAsFixed(1)} Hz',
          style: const TextStyle(fontSize: 14, fontWeight: FontWeight.bold),
        ),
      ],
    );
  }

  Widget _buildSuggestions(List<dynamic> suggestions) {
    if (suggestions.isEmpty) {
      return const SizedBox.shrink();
    }

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Row(
          children: [
            Icon(Icons.tips_and_updates, color: Colors.amber),
            SizedBox(width: 8),
            Text(
              'Suggestions for Improvement',
              style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
            ),
          ],
        ),
        const SizedBox(height: 12),
        ...suggestions.map((suggestion) {
          return Padding(
            padding: const EdgeInsets.only(bottom: 8),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Icon(Icons.check, size: 20, color: Colors.green),
                const SizedBox(width: 8),
                Expanded(
                  child: Text(
                    suggestion.toString(),
                    style: const TextStyle(fontSize: 14),
                  ),
                ),
              ],
            ),
          );
        }).toList(),
      ],
    );
  }
}
