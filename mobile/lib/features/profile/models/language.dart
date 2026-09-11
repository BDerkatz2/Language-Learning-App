/// Language model for the language library
class Language {
  final String code;
  final String name;
  final String region;
  final String? parentLanguage;
  final bool isTonal;
  final bool isPitchAccent;
  final int? numberOfTones;
  final String supportLevel; // FULL, PARTIAL, EXPERIMENTAL
  final List<String> specialFeatures;
  final String writingSystem;
  final int estimatedSpeakers; // in millions
  final bool hasDialects;
  final List<String> alternativeNames; // For search: Teochew/Chaozhou, etc.

  const Language({
    required this.code,
    required this.name,
    required this.region,
    this.parentLanguage,
    required this.isTonal,
    this.isPitchAccent = false,
    this.numberOfTones,
    required this.supportLevel,
    required this.specialFeatures,
    required this.writingSystem,
    required this.estimatedSpeakers,
    this.hasDialects = false,
    this.alternativeNames = const [],
  });

  factory Language.fromJson(Map<String, dynamic> json) {
    return Language(
      code: json['code'] as String,
      name: json['name'] as String,
      region: json['region'] as String,
      parentLanguage: json['parent_language'] as String?,
      isTonal: json['is_tonal'] as bool? ?? false,
      isPitchAccent: json['is_pitch_accent'] as bool? ?? false,
      numberOfTones: json['number_of_tones'] as int?,
      supportLevel: json['support_level'] as String,
      specialFeatures: (json['special_features'] as List<dynamic>?)
              ?.map((e) => e.toString())
              .toList() ??
          [],
      writingSystem: json['writing_system'] as String,
      estimatedSpeakers: json['estimated_speakers'] as int? ?? 0,
      hasDialects: json['has_dialects'] as bool? ?? false,
      alternativeNames: (json['alternative_names'] as List<dynamic>?)
              ?.map((e) => e.toString())
              .toList() ??
          [],
    );
  }

  bool get isFullySupported => supportLevel == 'FULL';
  bool get isPopular => estimatedSpeakers > 50;
  bool get isRecommended => isFullySupported || isPopular;

  String get displayName {
    if (parentLanguage != null) {
      return '$name ($parentLanguage)';
    }
    return name;
  }

  String get supportBadge {
    switch (supportLevel) {
      case 'FULL':
        return '✅ Full Support';
      case 'PARTIAL':
        return '⚠️ Partial Support';
      case 'EXPERIMENTAL':
        return '🧪 Experimental';
      default:
        return '❌ Limited';
    }
  }
}
