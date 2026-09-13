import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

// Writing practice state
enum WritingState { idle, analyzing, completed }

class WritingPracticeNotifier extends StateNotifier<WritingState> {
  WritingPracticeNotifier() : super(WritingState.idle);

  void setAnalyzing() => state = WritingState.analyzing;
  void setCompleted() => state = WritingState.completed;
  void reset() => state = WritingState.idle;
}

final writingPracticeProvider =
    StateNotifierProvider<WritingPracticeNotifier, WritingState>((ref) {
  return WritingPracticeNotifier();
});

// Writing practice screen
class WritingPracticeScreen extends ConsumerStatefulWidget {
  const WritingPracticeScreen({Key? key}) : super(key: key);

  @override
  ConsumerState<WritingPracticeScreen> createState() =>
      _WritingPracticeScreenState();
}

class _WritingPracticeScreenState extends ConsumerState<WritingPracticeScreen> {
  final _textController = TextEditingController();
  final _focusNode = FocusNode();

  // Practice prompt
  final String _prompt = "Describe your daily routine in Spanish";
  final String _language = "Spanish";

  // Results (mock data for now)
  WritingFeedback? _feedback;

  @override
  void dispose() {
    _textController.dispose();
    _focusNode.dispose();
    super.dispose();
  }

  Future<void> _submitForAnalysis() async {
    if (_textController.text.trim().isEmpty) return;

    _focusNode.unfocus(); // Hide keyboard
    ref.read(writingPracticeProvider.notifier).setAnalyzing();

    // Simulate API call for writing analysis
    await _analyzeWriting();
  }

  Future<void> _analyzeWriting() async {
    // Simulate processing time
    await Future.delayed(const Duration(seconds: 2));

    // TODO: Send text to backend for Claude AI analysis
    // For now, using mock data
    setState(() {
      _feedback = WritingFeedback(
        originalText: _textController.text,
        fluencyScore: 82.0,
        grammarScore: 88.0,
        vocabularyScore: 75.0,
        corrections: [
          Correction(
            original: "Me despierto",
            corrected: "Me despierto",
            explanation: "Correct usage of reflexive verb",
            severity: CorrectionSeverity.correct,
          ),
          Correction(
            original: "a los 7 AM",
            corrected: "a las 7 de la mañana",
            explanation:
                "More natural to say 'de la mañana' instead of 'AM' in Spanish",
            severity: CorrectionSeverity.suggestion,
          ),
          Correction(
            original: "hago ejercicio",
            corrected: "hago ejercicio",
            explanation: "Perfect! Natural colloquial expression",
            severity: CorrectionSeverity.correct,
          ),
          Correction(
            original: "como desayuno",
            corrected: "desayuno / tomo el desayuno",
            explanation:
                "In Spanish, use 'desayunar' (verb) not 'comer desayuno'",
            severity: CorrectionSeverity.error,
          ),
        ],
        suggestions: [
          "Consider using more varied vocabulary for daily activities",
          "Try adding time connectors like 'luego', 'después', 'más tarde'",
          "Your sentence structure is good, but could be more natural",
        ],
        colloquialAlternatives: [
          ColloquialAlternative(
            formal: "Me levanto temprano",
            colloquial: "Me levanto tempranito / Madrugo",
            context:
                "Native speakers often use diminutives or shorter expressions",
          ),
          ColloquialAlternative(
            formal: "Realizo ejercicio físico",
            colloquial: "Hago ejercicio / Me pongo en forma",
            context: "More natural in everyday conversation",
          ),
        ],
      );
    });

    ref.read(writingPracticeProvider.notifier).setCompleted();
  }

  void _reset() {
    setState(() {
      _textController.clear();
      _feedback = null;
    });
    ref.read(writingPracticeProvider.notifier).reset();
  }

  @override
  Widget build(BuildContext context) {
    final writingState = ref.watch(writingPracticeProvider);

    return Scaffold(
      appBar: AppBar(
        title: const Text('Writing Practice'),
        actions: [
          if (writingState == WritingState.completed)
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
                  color: Colors.green.withOpacity(0.1),
                  borderRadius: BorderRadius.circular(20),
                ),
                child: Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    const Icon(Icons.language, size: 16, color: Colors.green),
                    const SizedBox(width: 8),
                    Text(
                      _language,
                      style: const TextStyle(
                        color: Colors.green,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 24),

              // Prompt card
              Card(
                elevation: 2,
                child: Padding(
                  padding: const EdgeInsets.all(20.0),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          const Icon(Icons.lightbulb_outline,
                              color: Colors.green),
                          const SizedBox(width: 8),
                          const Text(
                            'Writing Prompt',
                            style: TextStyle(
                              fontSize: 16,
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 12),
                      Text(
                        _prompt,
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

              // Writing input or results
              if (writingState == WritingState.idle ||
                  writingState == WritingState.analyzing)
                _buildWritingInput(writingState),

              if (writingState == WritingState.completed && _feedback != null)
                _buildResults(),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildWritingInput(WritingState state) {
    final isAnalyzing = state == WritingState.analyzing;

    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        // Text input
        Card(
          child: Padding(
            padding: const EdgeInsets.all(16.0),
            child: TextField(
              controller: _textController,
              focusNode: _focusNode,
              maxLines: 10,
              enabled: !isAnalyzing,
              decoration: const InputDecoration(
                hintText: 'Start writing here...',
                border: InputBorder.none,
              ),
              style: const TextStyle(fontSize: 16),
            ),
          ),
        ),
        const SizedBox(height: 16),

        // Character count
        Text(
          '${_textController.text.length} characters',
          style: TextStyle(
            color: Colors.grey[600],
            fontSize: 14,
          ),
          textAlign: TextAlign.right,
        ),
        const SizedBox(height: 24),

        // Submit button
        SizedBox(
          height: 56,
          child: ElevatedButton.icon(
            onPressed: isAnalyzing ? null : _submitForAnalysis,
            icon: isAnalyzing
                ? const SizedBox(
                    width: 20,
                    height: 20,
                    child: CircularProgressIndicator(
                      strokeWidth: 2,
                      valueColor: AlwaysStoppedAnimation<Color>(Colors.white),
                    ),
                  )
                : const Icon(Icons.send),
            label: Text(
              isAnalyzing ? 'Analyzing...' : 'Get Feedback',
              style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w600),
            ),
            style: ElevatedButton.styleFrom(
              backgroundColor: Colors.green,
              foregroundColor: Colors.white,
            ),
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
                'Grammar',
                _feedback!.grammarScore,
                Icons.check_circle_outline,
                Colors.blue,
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: _buildScoreCard(
                'Vocabulary',
                _feedback!.vocabularyScore,
                Icons.book,
                Colors.purple,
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
                _feedback!.fluencyScore,
                Icons.speed,
                Colors.green,
              ),
            ),
            const SizedBox(width: 12),
            Expanded(child: Container()), // Spacer
          ],
        ),
        const SizedBox(height: 24),

        // Corrections
        Card(
          child: Padding(
            padding: const EdgeInsets.all(16.0),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Row(
                  children: [
                    Icon(Icons.edit, color: Colors.green),
                    SizedBox(width: 8),
                    Text(
                      'Corrections',
                      style: TextStyle(
                        fontSize: 18,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 16),
                ..._feedback!.corrections
                    .map((c) => _buildCorrectionItem(c))
                    .toList(),
              ],
            ),
          ),
        ),
        const SizedBox(height: 16),

        // Suggestions
        Card(
          child: Padding(
            padding: const EdgeInsets.all(16.0),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Row(
                  children: [
                    Icon(Icons.tips_and_updates, color: Colors.orange),
                    SizedBox(width: 8),
                    Text(
                      'Suggestions',
                      style: TextStyle(
                        fontSize: 18,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 16),
                ..._feedback!.suggestions
                    .map((s) => Padding(
                          padding: const EdgeInsets.only(bottom: 12),
                          child: Row(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              const Text('💡 ', style: TextStyle(fontSize: 16)),
                              Expanded(
                                  child: Text(s,
                                      style: const TextStyle(fontSize: 15))),
                            ],
                          ),
                        ))
                    .toList(),
              ],
            ),
          ),
        ),
        const SizedBox(height: 16),

        // Colloquial alternatives
        Card(
          child: Padding(
            padding: const EdgeInsets.all(16.0),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Row(
                  children: [
                    Icon(Icons.chat_bubble_outline, color: Colors.blue),
                    SizedBox(width: 8),
                    Text(
                      'Sound More Natural',
                      style: TextStyle(
                        fontSize: 18,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 16),
                ..._feedback!.colloquialAlternatives
                    .map((a) => _buildAlternativeItem(a))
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
              'Write Another',
              style: TextStyle(fontSize: 18, fontWeight: FontWeight.w600),
            ),
            style: ElevatedButton.styleFrom(
              backgroundColor: Colors.green,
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

  Widget _buildCorrectionItem(Correction correction) {
    Color color;
    IconData icon;

    switch (correction.severity) {
      case CorrectionSeverity.error:
        color = Colors.red;
        icon = Icons.error_outline;
        break;
      case CorrectionSeverity.suggestion:
        color = Colors.orange;
        icon = Icons.warning_amber;
        break;
      case CorrectionSeverity.correct:
        color = Colors.green;
        icon = Icons.check_circle_outline;
        break;
    }

    return Container(
      margin: const EdgeInsets.only(bottom: 16),
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: color.withOpacity(0.1),
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: color.withOpacity(0.3)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(icon, color: color, size: 20),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                  correction.original,
                  style: TextStyle(
                    fontSize: 16,
                    fontWeight: FontWeight.w600,
                    decoration: correction.severity == CorrectionSeverity.error
                        ? TextDecoration.lineThrough
                        : null,
                  ),
                ),
              ),
            ],
          ),
          if (correction.original != correction.corrected) ...[
            const SizedBox(height: 8),
            Row(
              children: [
                const Icon(Icons.arrow_forward, size: 16),
                const SizedBox(width: 8),
                Expanded(
                  child: Text(
                    correction.corrected,
                    style: TextStyle(
                      fontSize: 16,
                      fontWeight: FontWeight.w600,
                      color: color,
                    ),
                  ),
                ),
              ],
            ),
          ],
          const SizedBox(height: 8),
          Text(
            correction.explanation,
            style: TextStyle(
              fontSize: 14,
              color: Colors.grey[700],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildAlternativeItem(ColloquialAlternative alternative) {
    return Container(
      margin: const EdgeInsets.only(bottom: 16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Container(
            padding: const EdgeInsets.all(8),
            decoration: BoxDecoration(
              color: Colors.grey[200],
              borderRadius: BorderRadius.circular(8),
            ),
            child: Text(
              '📝 Formal: ${alternative.formal}',
              style: const TextStyle(fontSize: 15),
            ),
          ),
          const SizedBox(height: 8),
          Container(
            padding: const EdgeInsets.all(8),
            decoration: BoxDecoration(
              color: Colors.blue.withOpacity(0.1),
              borderRadius: BorderRadius.circular(8),
            ),
            child: Text(
              '💬 Colloquial: ${alternative.colloquial}',
              style: const TextStyle(
                fontSize: 15,
                fontWeight: FontWeight.w600,
              ),
            ),
          ),
          const SizedBox(height: 4),
          Text(
            alternative.context,
            style: TextStyle(
              fontSize: 13,
              color: Colors.grey[600],
              fontStyle: FontStyle.italic,
            ),
          ),
        ],
      ),
    );
  }
}

// Models
enum CorrectionSeverity { error, suggestion, correct }

class Correction {
  final String original;
  final String corrected;
  final String explanation;
  final CorrectionSeverity severity;

  Correction({
    required this.original,
    required this.corrected,
    required this.explanation,
    required this.severity,
  });
}

class ColloquialAlternative {
  final String formal;
  final String colloquial;
  final String context;

  ColloquialAlternative({
    required this.formal,
    required this.colloquial,
    required this.context,
  });
}

class WritingFeedback {
  final String originalText;
  final double fluencyScore;
  final double grammarScore;
  final double vocabularyScore;
  final List<Correction> corrections;
  final List<String> suggestions;
  final List<ColloquialAlternative> colloquialAlternatives;

  WritingFeedback({
    required this.originalText,
    required this.fluencyScore,
    required this.grammarScore,
    required this.vocabularyScore,
    required this.corrections,
    required this.suggestions,
    required this.colloquialAlternatives,
  });
}
