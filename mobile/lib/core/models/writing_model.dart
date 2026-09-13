class WritingAnalysisResult {
  final String submissionId;
  final WritingAnalysis analysis;

  WritingAnalysisResult({
    required this.submissionId,
    required this.analysis,
  });

  factory WritingAnalysisResult.fromJson(Map<String, dynamic> json) {
    return WritingAnalysisResult(
      submissionId: json['submission_id'],
      analysis: WritingAnalysis.fromJson(json['analysis']),
    );
  }
}

class WritingAnalysis {
  final List<GrammarError> grammarErrors;
  final List<VocabularySuggestion> vocabularySuggestions;
  final List<StyleImprovement> styleImprovements;
  final int overallScore;

  WritingAnalysis({
    required this.grammarErrors,
    required this.vocabularySuggestions,
    required this.styleImprovements,
    required this.overallScore,
  });

  factory WritingAnalysis.fromJson(Map<String, dynamic> json) {
    return WritingAnalysis(
      grammarErrors: (json['grammar_errors'] as List?)
              ?.map((e) => GrammarError.fromJson(e))
              .toList() ??
          [],
      vocabularySuggestions: (json['vocabulary_suggestions'] as List?)
              ?.map((e) => VocabularySuggestion.fromJson(e))
              .toList() ??
          [],
      styleImprovements: (json['style_improvements'] as List?)
              ?.map((e) => StyleImprovement.fromJson(e))
              .toList() ??
          [],
      overallScore: json['overall_score'] ?? 0,
    );
  }
}

class GrammarError {
  final String error;
  final String correction;
  final String explanation;

  GrammarError({
    required this.error,
    required this.correction,
    required this.explanation,
  });

  factory GrammarError.fromJson(Map<String, dynamic> json) {
    return GrammarError(
      error: json['error'],
      correction: json['correction'],
      explanation: json['explanation'],
    );
  }
}

class VocabularySuggestion {
  final String word;
  final String suggestion;
  final String reason;

  VocabularySuggestion({
    required this.word,
    required this.suggestion,
    required this.reason,
  });

  factory VocabularySuggestion.fromJson(Map<String, dynamic> json) {
    return VocabularySuggestion(
      word: json['word'],
      suggestion: json['suggestion'],
      reason: json['reason'],
    );
  }
}

class StyleImprovement {
  final String original;
  final String improved;
  final String reason;

  StyleImprovement({
    required this.original,
    required this.improved,
    required this.reason,
  });

  factory StyleImprovement.fromJson(Map<String, dynamic> json) {
    return StyleImprovement(
      original: json['original'],
      improved: json['improved'],
      reason: json['reason'],
    );
  }
}

class WritingStats {
  final int totalSubmissions;
  final double averageScore;
  final Map<String, int> errorTypes;
  final List<String> strengths;
  final List<String> areasForImprovement;

  WritingStats({
    required this.totalSubmissions,
    required this.averageScore,
    required this.errorTypes,
    required this.strengths,
    required this.areasForImprovement,
  });

  factory WritingStats.fromJson(Map<String, dynamic> json) {
    return WritingStats(
      totalSubmissions: json['total_submissions'],
      averageScore: (json['average_score'] as num).toDouble(),
      errorTypes: Map<String, int>.from(json['error_types'] ?? {}),
      strengths: List<String>.from(json['strengths'] ?? []),
      areasForImprovement:
          List<String>.from(json['areas_for_improvement'] ?? []),
    );
  }
}
