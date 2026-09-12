/// Analytics and progress tracking models
library;

import 'package:json_annotation/json_annotation.dart';

part 'analytics.g.dart';

@JsonSerializable()
class AnalyticsOverview {
  final String userId;
  final AnalyticsSummary summary;
  final RecentActivity recentActivity;
  final String timestamp;

  AnalyticsOverview({
    required this.userId,
    required this.summary,
    required this.recentActivity,
    required this.timestamp,
  });

  factory AnalyticsOverview.fromJson(Map<String, dynamic> json) =>
      _$AnalyticsOverviewFromJson(json);

  Map<String, dynamic> toJson() => _$AnalyticsOverviewToJson(this);
}

@JsonSerializable()
class AnalyticsSummary {
  final int lessonsCompleted;
  final int totalStudyTimeMinutes;
  final double averageScore;
  final int currentStreakDays;
  final int totalXp;
  final int currentLevel;
  final int xpToNextLevel;
  final int achievementsUnlocked;

  AnalyticsSummary({
    required this.lessonsCompleted,
    required this.totalStudyTimeMinutes,
    required this.averageScore,
    required this.currentStreakDays,
    required this.totalXp,
    required this.currentLevel,
    required this.xpToNextLevel,
    required this.achievementsUnlocked,
  });

  factory AnalyticsSummary.fromJson(Map<String, dynamic> json) =>
      _$AnalyticsSummaryFromJson(json);

  Map<String, dynamic> toJson() => _$AnalyticsSummaryToJson(this);

  String get studyTimeFormatted {
    final hours = totalStudyTimeMinutes ~/ 60;
    final minutes = totalStudyTimeMinutes % 60;
    if (hours > 0) {
      return '${hours}h ${minutes}m';
    }
    return '${minutes}m';
  }

  double get levelProgress {
    final xpForCurrentLevel = (currentLevel - 1) * 100;
    final xpForNextLevel = currentLevel * 100;
    final totalNeeded = xpForNextLevel - xpForCurrentLevel;
    final currentProgress = totalXp - xpForCurrentLevel;
    return currentProgress / totalNeeded;
  }
}

@JsonSerializable()
class RecentActivity {
  final int todayMinutes;
  final int thisWeekMinutes;
  final int thisMonthMinutes;

  RecentActivity({
    required this.todayMinutes,
    required this.thisWeekMinutes,
    required this.thisMonthMinutes,
  });

  factory RecentActivity.fromJson(Map<String, dynamic> json) =>
      _$RecentActivityFromJson(json);

  Map<String, dynamic> toJson() => _$RecentActivityToJson(this);
}

@JsonSerializable()
class LanguageProgress {
  final String language;
  final int lessonsCompleted;
  final double averageScore;
  final int totalStudyTimeMinutes;

  LanguageProgress({
    required this.language,
    required this.lessonsCompleted,
    required this.averageScore,
    required this.totalStudyTimeMinutes,
  });

  factory LanguageProgress.fromJson(Map<String, dynamic> json) =>
      _$LanguageProgressFromJson(json);

  Map<String, dynamic> toJson() => _$LanguageProgressToJson(this);
}

@JsonSerializable()
class ActivityHistory {
  final int periodDays;
  final List<DailyActivity> activity;
  final int totalDaysActive;

  ActivityHistory({
    required this.periodDays,
    required this.activity,
    required this.totalDaysActive,
  });

  factory ActivityHistory.fromJson(Map<String, dynamic> json) =>
      _$ActivityHistoryFromJson(json);

  Map<String, dynamic> toJson() => _$ActivityHistoryToJson(this);
}

@JsonSerializable()
class DailyActivity {
  final String date;
  final int lessonsCompleted;
  final int studyTimeMinutes;

  DailyActivity({
    required this.date,
    required this.lessonsCompleted,
    required this.studyTimeMinutes,
  });

  factory DailyActivity.fromJson(Map<String, dynamic> json) =>
      _$DailyActivityFromJson(json);

  Map<String, dynamic> toJson() => _$DailyActivityToJson(this);

  DateTime get dateTime => DateTime.parse(date);
}

@JsonSerializable()
class SkillBreakdown {
  final SkillStats speaking;
  final SkillStats writing;
  final VocabularyStats vocabulary;

  SkillBreakdown({
    required this.speaking,
    required this.writing,
    required this.vocabulary,
  });

  factory SkillBreakdown.fromJson(Map<String, dynamic> json) =>
      _$SkillBreakdownFromJson(json);

  Map<String, dynamic> toJson() => _$SkillBreakdownToJson(this);
}

@JsonSerializable()
class SkillStats {
  final int totalSessions;
  final double averageScore;

  SkillStats({
    required this.totalSessions,
    required this.averageScore,
  });

  factory SkillStats.fromJson(Map<String, dynamic> json) =>
      _$SkillStatsFromJson(json);

  Map<String, dynamic> toJson() => _$SkillStatsToJson(this);
}

@JsonSerializable()
class VocabularyStats {
  final int totalWords;
  final double averageMastery;

  VocabularyStats({
    required this.totalWords,
    required this.averageMastery,
  });

  factory VocabularyStats.fromJson(Map<String, dynamic> json) =>
      _$VocabularyStatsFromJson(json);

  Map<String, dynamic> toJson() => _$VocabularyStatsToJson(this);
}

@JsonSerializable()
class AchievementProgress {
  final List<UnlockedAchievement> unlocked;
  final int totalUnlocked;
  final Map<String, Milestone> milestones;

  AchievementProgress({
    required this.unlocked,
    required this.totalUnlocked,
    required this.milestones,
  });

  factory AchievementProgress.fromJson(Map<String, dynamic> json) =>
      _$AchievementProgressFromJson(json);

  Map<String, dynamic> toJson() => _$AchievementProgressToJson(this);
}

@JsonSerializable()
class UnlockedAchievement {
  final String id;
  final String name;
  final String description;
  final String unlockedAt;

  UnlockedAchievement({
    required this.id,
    required this.name,
    required this.description,
    required this.unlockedAt,
  });

  factory UnlockedAchievement.fromJson(Map<String, dynamic> json) =>
      _$UnlockedAchievementFromJson(json);

  Map<String, dynamic> toJson() => _$UnlockedAchievementToJson(this);

  DateTime get unlockedDate => DateTime.parse(unlockedAt);
}

@JsonSerializable()
class Milestone {
  final int threshold;
  final int current;

  Milestone({
    required this.threshold,
    required this.current,
  });

  factory Milestone.fromJson(Map<String, dynamic> json) =>
      _$MilestoneFromJson(json);

  Map<String, dynamic> toJson() => _$MilestoneToJson(this);

  double get progress => (current / threshold).clamp(0.0, 1.0);

  bool get isComplete => current >= threshold;
}

@JsonSerializable()
class ComparativeStats {
  final int? userRank;
  final int totalUsers;
  final double? percentile;
  final int userXp;
  final String comparison;

  ComparativeStats({
    required this.userRank,
    required this.totalUsers,
    required this.percentile,
    required this.userXp,
    required this.comparison,
  });

  factory ComparativeStats.fromJson(Map<String, dynamic> json) =>
      _$ComparativeStatsFromJson(json);

  Map<String, dynamic> toJson() => _$ComparativeStatsToJson(this);
}

@JsonSerializable()
class StudyPatterns {
  final Map<String, DayActivity> byDayOfWeek;
  final String peakStudyTime;
  final double averageSessionMinutes;
  final String? mostActiveDay;

  StudyPatterns({
    required this.byDayOfWeek,
    required this.peakStudyTime,
    required this.averageSessionMinutes,
    this.mostActiveDay,
  });

  factory StudyPatterns.fromJson(Map<String, dynamic> json) =>
      _$StudyPatternsFromJson(json);

  Map<String, dynamic> toJson() => _$StudyPatternsToJson(this);
}

@JsonSerializable()
class DayActivity {
  final int sessions;
  final int minutes;

  DayActivity({
    required this.sessions,
    required this.minutes,
  });

  factory DayActivity.fromJson(Map<String, dynamic> json) =>
      _$DayActivityFromJson(json);

  Map<String, dynamic> toJson() => _$DayActivityToJson(this);
}

@JsonSerializable()
class CompleteDashboard {
  final AnalyticsOverview overview;
  final SkillBreakdown skills;
  final AchievementProgress achievements;
  final StudyPatterns patterns;
  final ComparativeStats? comparison;

  CompleteDashboard({
    required this.overview,
    required this.skills,
    required this.achievements,
    required this.patterns,
    this.comparison,
  });

  factory CompleteDashboard.fromJson(Map<String, dynamic> json) =>
      _$CompleteDashboardFromJson(json);

  Map<String, dynamic> toJson() => _$CompleteDashboardToJson(this);
}
