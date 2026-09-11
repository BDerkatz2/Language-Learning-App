class ToneLanguage {
  final String code;
  final String name;
  final String supportLevel;
  final int numberOfTones;
  final bool hasSandhi;

  ToneLanguage({
    required this.code,
    required this.name,
    required this.supportLevel,
    required this.numberOfTones,
    required this.hasSandhi,
  });

  factory ToneLanguage.fromJson(Map<String, dynamic> json) {
    return ToneLanguage(
      code: json['code'],
      name: json['name'],
      supportLevel: json['support_level'],
      numberOfTones: json['number_of_tones'],
      hasSandhi: json['has_sandhi'] ?? false,
    );
  }
}

class PitchAccentLanguage {
  final String code;
  final String name;
  final String supportLevel;
  final int accentTypes;

  PitchAccentLanguage({
    required this.code,
    required this.name,
    required this.supportLevel,
    required this.accentTypes,
  });

  factory PitchAccentLanguage.fromJson(Map<String, dynamic> json) {
    return PitchAccentLanguage(
      code: json['code'],
      name: json['name'],
      supportLevel: json['support_level'],
      accentTypes: json['accent_types'],
    );
  }
}

class ToneSystemInfo {
  final String language;
  final String type;
  final String description;
  final ToneComplexity complexity;
  final List<String> patterns;
  final String? learningDifficulty;

  ToneSystemInfo({
    required this.language,
    required this.type,
    required this.description,
    required this.complexity,
    required this.patterns,
    this.learningDifficulty,
  });

  factory ToneSystemInfo.fromJson(Map<String, dynamic> json) {
    return ToneSystemInfo(
      language: json['language'],
      type: json['type'],
      description: json['description'],
      complexity: ToneComplexity.fromJson(json['complexity']),
      patterns: List<String>.from(json['patterns'] ?? []),
      learningDifficulty: json['learning_difficulty'],
    );
  }
}

class ToneComplexity {
  final int numberOfTones;
  final String scope;
  final bool hasContours;
  final bool hasRegisters;
  final String toneSandhi;
  final bool phonation;
  final bool downdrift;

  ToneComplexity({
    required this.numberOfTones,
    required this.scope,
    required this.hasContours,
    required this.hasRegisters,
    required this.toneSandhi,
    required this.phonation,
    required this.downdrift,
  });

  factory ToneComplexity.fromJson(Map<String, dynamic> json) {
    return ToneComplexity(
      numberOfTones: json['number_of_tones'],
      scope: json['scope'],
      hasContours: json['has_contours'],
      hasRegisters: json['has_registers'],
      toneSandhi: json['tone_sandhi'],
      phonation: json['phonation'],
      downdrift: json['downdrift'],
    );
  }
}

class ToneDetectionResult {
  final bool success;
  final String toneSystemType;
  final String scope;
  final String recognizedText;
  final String? referenceText;
  final Map<String, dynamic> toneAnalysis;
  final double overallAccuracy;
  final String? feedback;

  ToneDetectionResult({
    required this.success,
    required this.toneSystemType,
    required this.scope,
    required this.recognizedText,
    this.referenceText,
    required this.toneAnalysis,
    required this.overallAccuracy,
    this.feedback,
  });

  factory ToneDetectionResult.fromJson(Map<String, dynamic> json) {
    return ToneDetectionResult(
      success: json['success'],
      toneSystemType: json['tone_system_type'],
      scope: json['scope'],
      recognizedText: json['recognized_text'],
      referenceText: json['reference_text'],
      toneAnalysis: json['tone_analysis'],
      overallAccuracy: (json['overall_accuracy'] as num).toDouble(),
      feedback: json['feedback'],
    );
  }
}
