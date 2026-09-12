import 'package:hive/hive.dart';

part 'tone_progress_model.g.dart';

@HiveType(typeId: 3)
class ToneProgressModel extends HiveObject {
  @HiveField(0)
  String userId;

  @HiveField(1)
  String language;

  @HiveField(2)
  String phrase;

  @HiveField(3)
  int attemptCount;

  @HiveField(4)
  double bestScore;

  @HiveField(5)
  double averageScore;

  @HiveField(6)
  DateTime lastAttempt;

  @HiveField(7)
  DateTime firstAttempt;

  @HiveField(8)
  List<ToneAttempt> attempts;

  @HiveField(9)
  Map<String, dynamic> metadata;

  ToneProgressModel({
    required this.userId,
    required this.language,
    required this.phrase,
    this.attemptCount = 0,
    this.bestScore = 0.0,
    this.averageScore = 0.0,
    required this.lastAttempt,
    required this.firstAttempt,
    List<ToneAttempt>? attempts,
    Map<String, dynamic>? metadata,
  })  : attempts = attempts ?? [],
        metadata = metadata ?? {};

  void addAttempt(ToneAttempt attempt) {
    attempts.add(attempt);
    attemptCount++;
    lastAttempt = attempt.timestamp;

    if (attempt.score > bestScore) {
      bestScore = attempt.score;
    }

    averageScore =
        attempts.map((a) => a.score).reduce((a, b) => a + b) / attempts.length;
  }

  Map<String, dynamic> toJson() => {
        'userId': userId,
        'language': language,
        'phrase': phrase,
        'attemptCount': attemptCount,
        'bestScore': bestScore,
        'averageScore': averageScore,
        'lastAttempt': lastAttempt.toIso8601String(),
        'firstAttempt': firstAttempt.toIso8601String(),
        'attempts': attempts.map((a) => a.toJson()).toList(),
        'metadata': metadata,
      };

  factory ToneProgressModel.fromJson(Map<String, dynamic> json) {
    return ToneProgressModel(
      userId: json['userId'],
      language: json['language'],
      phrase: json['phrase'],
      attemptCount: json['attemptCount'] ?? 0,
      bestScore: (json['bestScore'] ?? 0.0).toDouble(),
      averageScore: (json['averageScore'] ?? 0.0).toDouble(),
      lastAttempt: DateTime.parse(json['lastAttempt']),
      firstAttempt: DateTime.parse(json['firstAttempt']),
      attempts: (json['attempts'] as List<dynamic>?)
              ?.map((a) => ToneAttempt.fromJson(a))
              .toList() ??
          [],
      metadata: json['metadata'] ?? {},
    );
  }
}

@HiveType(typeId: 4)
class ToneAttempt extends HiveObject {
  @HiveField(0)
  DateTime timestamp;

  @HiveField(1)
  double score;

  @HiveField(2)
  Map<String, dynamic> analysis;

  @HiveField(3)
  String? audioPath;

  @HiveField(4)
  bool syncedToServer;

  ToneAttempt({
    required this.timestamp,
    required this.score,
    required this.analysis,
    this.audioPath,
    this.syncedToServer = false,
  });

  Map<String, dynamic> toJson() => {
        'timestamp': timestamp.toIso8601String(),
        'score': score,
        'analysis': analysis,
        'audioPath': audioPath,
        'syncedToServer': syncedToServer,
      };

  factory ToneAttempt.fromJson(Map<String, dynamic> json) {
    return ToneAttempt(
      timestamp: DateTime.parse(json['timestamp']),
      score: (json['score'] ?? 0.0).toDouble(),
      analysis: json['analysis'] ?? {},
      audioPath: json['audioPath'],
      syncedToServer: json['syncedToServer'] ?? false,
    );
  }
}
