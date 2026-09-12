/// Models for tone practice games
library;

enum GameType {
  toneMatching,
  minimalPairs,
  toneSandhi,
}

enum DifficultyLevel {
  beginner,
  intermediate,
  advanced,
  expert,
}

class ToneChallenge {
  final String id;
  final GameType type;
  final String targetWord;
  final String targetTone;
  final String? audioUrl;
  final List<String> options;
  final String correctAnswer;
  final DifficultyLevel difficulty;
  final String? hint;
  final int points;

  ToneChallenge({
    required this.id,
    required this.type,
    required this.targetWord,
    required this.targetTone,
    this.audioUrl,
    required this.options,
    required this.correctAnswer,
    required this.difficulty,
    this.hint,
    required this.points,
  });
}

class MinimalPair {
  final String word1;
  final String word2;
  final String tone1;
  final String tone2;
  final String meaning1;
  final String meaning2;
  final String? audioUrl1;
  final String? audioUrl2;

  MinimalPair({
    required this.word1,
    required this.word2,
    required this.tone1,
    required this.tone2,
    required this.meaning1,
    required this.meaning2,
    this.audioUrl1,
    this.audioUrl2,
  });
}

class ToneSandhiRule {
  final String id;
  final String description;
  final String baseForm;
  final String changedForm;
  final String example;
  final String? audioUrl;
  final DifficultyLevel difficulty;

  ToneSandhiRule({
    required this.id,
    required this.description,
    required this.baseForm,
    required this.changedForm,
    required this.example,
    this.audioUrl,
    required this.difficulty,
  });
}

class GameSession {
  final String id;
  final GameType type;
  final DifficultyLevel difficulty;
  final String language;
  final DateTime startTime;
  DateTime? endTime;
  final List<ChallengeResult> results;
  int currentChallengeIndex;
  int totalScore;
  int streak;
  int maxStreak;

  GameSession({
    required this.id,
    required this.type,
    required this.difficulty,
    required this.language,
    required this.startTime,
    this.endTime,
    this.results = const [],
    this.currentChallengeIndex = 0,
    this.totalScore = 0,
    this.streak = 0,
    this.maxStreak = 0,
  });

  double get accuracy {
    if (results.isEmpty) return 0.0;
    final correct = results.where((r) => r.isCorrect).length;
    return correct / results.length;
  }

  double get averageConfidence {
    if (results.isEmpty) return 0.0;
    final sum = results.fold<double>(0, (sum, r) => sum + r.confidence);
    return sum / results.length;
  }

  Duration get duration {
    final end = endTime ?? DateTime.now();
    return end.difference(startTime);
  }
}

class ChallengeResult {
  final String challengeId;
  final String userAnswer;
  final String correctAnswer;
  final bool isCorrect;
  final double confidence;
  final int timeSpentMs;
  final int pointsEarned;
  final DateTime timestamp;

  ChallengeResult({
    required this.challengeId,
    required this.userAnswer,
    required this.correctAnswer,
    required this.isCorrect,
    required this.confidence,
    required this.timeSpentMs,
    required this.pointsEarned,
    required this.timestamp,
  });
}

class LeaderboardEntry {
  final String userId;
  final String username;
  final String? avatarUrl;
  final int totalScore;
  final double accuracy;
  final int gamesPlayed;
  final int maxStreak;
  final DifficultyLevel highestDifficulty;
  final DateTime lastPlayedAt;

  LeaderboardEntry({
    required this.userId,
    required this.username,
    this.avatarUrl,
    required this.totalScore,
    required this.accuracy,
    required this.gamesPlayed,
    required this.maxStreak,
    required this.highestDifficulty,
    required this.lastPlayedAt,
  });
}

class GameStatistics {
  final int totalGamesPlayed;
  final int totalChallengesCompleted;
  final double overallAccuracy;
  final int totalScore;
  final int currentStreak;
  final int bestStreak;
  final Map<GameType, int> gamesPerType;
  final Map<DifficultyLevel, double> accuracyPerDifficulty;
  final List<String> masteredTones;
  final List<String> strugglingTones;

  GameStatistics({
    required this.totalGamesPlayed,
    required this.totalChallengesCompleted,
    required this.overallAccuracy,
    required this.totalScore,
    required this.currentStreak,
    required this.bestStreak,
    required this.gamesPerType,
    required this.accuracyPerDifficulty,
    required this.masteredTones,
    required this.strugglingTones,
  });
}
