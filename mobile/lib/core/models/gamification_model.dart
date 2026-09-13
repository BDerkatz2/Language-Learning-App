class GamificationStats {
  final int level;
  final int totalXp;
  final int xpForNextLevel;
  final int currentStreak;
  final int achievementsUnlocked;
  final int leaderboardRank;

  GamificationStats({
    required this.level,
    required this.totalXp,
    required this.xpForNextLevel,
    required this.currentStreak,
    required this.achievementsUnlocked,
    required this.leaderboardRank,
  });

  factory GamificationStats.fromJson(Map<String, dynamic> json) {
    return GamificationStats(
      level: json['level'],
      totalXp: json['total_xp'],
      xpForNextLevel: json['xp_for_next_level'],
      currentStreak: json['current_streak'],
      achievementsUnlocked: json['achievements_unlocked'],
      leaderboardRank: json['leaderboard_rank'],
    );
  }
}

class XpAwardResult {
  final int xpAwarded;
  final int newTotalXp;
  final int level;
  final bool levelUp;

  XpAwardResult({
    required this.xpAwarded,
    required this.newTotalXp,
    required this.level,
    required this.levelUp,
  });

  factory XpAwardResult.fromJson(Map<String, dynamic> json) {
    return XpAwardResult(
      xpAwarded: json['xp_awarded'],
      newTotalXp: json['new_total_xp'],
      level: json['level'],
      levelUp: json['level_up'],
    );
  }
}

class Achievement {
  final String id;
  final String name;
  final String description;
  final String category;
  final int xpReward;
  final bool unlocked;
  final DateTime? unlockedAt;
  final int progress;
  final int requirement;

  Achievement({
    required this.id,
    required this.name,
    required this.description,
    required this.category,
    required this.xpReward,
    required this.unlocked,
    this.unlockedAt,
    required this.progress,
    required this.requirement,
  });

  factory Achievement.fromJson(Map<String, dynamic> json) {
    return Achievement(
      id: json['id'],
      name: json['name'],
      description: json['description'],
      category: json['category'],
      xpReward: json['xp_reward'],
      unlocked: json['unlocked'],
      unlockedAt: json['unlocked_at'] != null
          ? DateTime.parse(json['unlocked_at'])
          : null,
      progress: json['progress'],
      requirement: json['requirement'],
    );
  }
}

class StreakInfo {
  final int currentStreak;
  final int longestStreak;
  final String status;
  final int? nextMilestone;

  StreakInfo({
    required this.currentStreak,
    required this.longestStreak,
    required this.status,
    this.nextMilestone,
  });

  factory StreakInfo.fromJson(Map<String, dynamic> json) {
    return StreakInfo(
      currentStreak: json['current_streak'],
      longestStreak: json['longest_streak'],
      status: json['status'],
      nextMilestone: json['next_milestone'],
    );
  }
}

class LeaderboardEntry {
  final int rank;
  final String userId;
  final String username;
  final int xp;
  final int level;

  LeaderboardEntry({
    required this.rank,
    required this.userId,
    required this.username,
    required this.xp,
    required this.level,
  });

  factory LeaderboardEntry.fromJson(Map<String, dynamic> json) {
    return LeaderboardEntry(
      rank: json['rank'],
      userId: json['user_id'],
      username: json['username'],
      xp: json['xp'],
      level: json['level'],
    );
  }
}
