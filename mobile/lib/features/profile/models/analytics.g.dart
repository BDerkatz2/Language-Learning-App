// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'analytics.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

AnalyticsOverview _$AnalyticsOverviewFromJson(Map<String, dynamic> json) =>
    AnalyticsOverview(
      userId: json['userId'] as String,
      summary:
          AnalyticsSummary.fromJson(json['summary'] as Map<String, dynamic>),
      recentActivity: RecentActivity.fromJson(
          json['recentActivity'] as Map<String, dynamic>),
      timestamp: json['timestamp'] as String,
    );

Map<String, dynamic> _$AnalyticsOverviewToJson(AnalyticsOverview instance) =>
    <String, dynamic>{
      'userId': instance.userId,
      'summary': instance.summary,
      'recentActivity': instance.recentActivity,
      'timestamp': instance.timestamp,
    };

AnalyticsSummary _$AnalyticsSummaryFromJson(Map<String, dynamic> json) =>
    AnalyticsSummary(
      lessonsCompleted: (json['lessonsCompleted'] as num).toInt(),
      totalStudyTimeMinutes: (json['totalStudyTimeMinutes'] as num).toInt(),
      averageScore: (json['averageScore'] as num).toDouble(),
      currentStreakDays: (json['currentStreakDays'] as num).toInt(),
      totalXp: (json['totalXp'] as num).toInt(),
      currentLevel: (json['currentLevel'] as num).toInt(),
      xpToNextLevel: (json['xpToNextLevel'] as num).toInt(),
      achievementsUnlocked: (json['achievementsUnlocked'] as num).toInt(),
    );

Map<String, dynamic> _$AnalyticsSummaryToJson(AnalyticsSummary instance) =>
    <String, dynamic>{
      'lessonsCompleted': instance.lessonsCompleted,
      'totalStudyTimeMinutes': instance.totalStudyTimeMinutes,
      'averageScore': instance.averageScore,
      'currentStreakDays': instance.currentStreakDays,
      'totalXp': instance.totalXp,
      'currentLevel': instance.currentLevel,
      'xpToNextLevel': instance.xpToNextLevel,
      'achievementsUnlocked': instance.achievementsUnlocked,
    };

RecentActivity _$RecentActivityFromJson(Map<String, dynamic> json) =>
    RecentActivity(
      todayMinutes: (json['todayMinutes'] as num).toInt(),
      thisWeekMinutes: (json['thisWeekMinutes'] as num).toInt(),
      thisMonthMinutes: (json['thisMonthMinutes'] as num).toInt(),
    );

Map<String, dynamic> _$RecentActivityToJson(RecentActivity instance) =>
    <String, dynamic>{
      'todayMinutes': instance.todayMinutes,
      'thisWeekMinutes': instance.thisWeekMinutes,
      'thisMonthMinutes': instance.thisMonthMinutes,
    };

LanguageProgress _$LanguageProgressFromJson(Map<String, dynamic> json) =>
    LanguageProgress(
      language: json['language'] as String,
      lessonsCompleted: (json['lessonsCompleted'] as num).toInt(),
      averageScore: (json['averageScore'] as num).toDouble(),
      totalStudyTimeMinutes: (json['totalStudyTimeMinutes'] as num).toInt(),
    );

Map<String, dynamic> _$LanguageProgressToJson(LanguageProgress instance) =>
    <String, dynamic>{
      'language': instance.language,
      'lessonsCompleted': instance.lessonsCompleted,
      'averageScore': instance.averageScore,
      'totalStudyTimeMinutes': instance.totalStudyTimeMinutes,
    };

ActivityHistory _$ActivityHistoryFromJson(Map<String, dynamic> json) =>
    ActivityHistory(
      periodDays: (json['periodDays'] as num).toInt(),
      activity: (json['activity'] as List<dynamic>)
          .map((e) => DailyActivity.fromJson(e as Map<String, dynamic>))
          .toList(),
      totalDaysActive: (json['totalDaysActive'] as num).toInt(),
    );

Map<String, dynamic> _$ActivityHistoryToJson(ActivityHistory instance) =>
    <String, dynamic>{
      'periodDays': instance.periodDays,
      'activity': instance.activity,
      'totalDaysActive': instance.totalDaysActive,
    };

DailyActivity _$DailyActivityFromJson(Map<String, dynamic> json) =>
    DailyActivity(
      date: json['date'] as String,
      lessonsCompleted: (json['lessonsCompleted'] as num).toInt(),
      studyTimeMinutes: (json['studyTimeMinutes'] as num).toInt(),
    );

Map<String, dynamic> _$DailyActivityToJson(DailyActivity instance) =>
    <String, dynamic>{
      'date': instance.date,
      'lessonsCompleted': instance.lessonsCompleted,
      'studyTimeMinutes': instance.studyTimeMinutes,
    };

SkillBreakdown _$SkillBreakdownFromJson(Map<String, dynamic> json) =>
    SkillBreakdown(
      speaking: SkillStats.fromJson(json['speaking'] as Map<String, dynamic>),
      writing: SkillStats.fromJson(json['writing'] as Map<String, dynamic>),
      vocabulary:
          VocabularyStats.fromJson(json['vocabulary'] as Map<String, dynamic>),
    );

Map<String, dynamic> _$SkillBreakdownToJson(SkillBreakdown instance) =>
    <String, dynamic>{
      'speaking': instance.speaking,
      'writing': instance.writing,
      'vocabulary': instance.vocabulary,
    };

SkillStats _$SkillStatsFromJson(Map<String, dynamic> json) => SkillStats(
      totalSessions: (json['totalSessions'] as num).toInt(),
      averageScore: (json['averageScore'] as num).toDouble(),
    );

Map<String, dynamic> _$SkillStatsToJson(SkillStats instance) =>
    <String, dynamic>{
      'totalSessions': instance.totalSessions,
      'averageScore': instance.averageScore,
    };

VocabularyStats _$VocabularyStatsFromJson(Map<String, dynamic> json) =>
    VocabularyStats(
      totalWords: (json['totalWords'] as num).toInt(),
      averageMastery: (json['averageMastery'] as num).toDouble(),
    );

Map<String, dynamic> _$VocabularyStatsToJson(VocabularyStats instance) =>
    <String, dynamic>{
      'totalWords': instance.totalWords,
      'averageMastery': instance.averageMastery,
    };

AchievementProgress _$AchievementProgressFromJson(Map<String, dynamic> json) =>
    AchievementProgress(
      unlocked: (json['unlocked'] as List<dynamic>)
          .map((e) => UnlockedAchievement.fromJson(e as Map<String, dynamic>))
          .toList(),
      totalUnlocked: (json['totalUnlocked'] as num).toInt(),
      milestones: (json['milestones'] as Map<String, dynamic>).map(
        (k, e) => MapEntry(k, Milestone.fromJson(e as Map<String, dynamic>)),
      ),
    );

Map<String, dynamic> _$AchievementProgressToJson(
        AchievementProgress instance) =>
    <String, dynamic>{
      'unlocked': instance.unlocked,
      'totalUnlocked': instance.totalUnlocked,
      'milestones': instance.milestones,
    };

UnlockedAchievement _$UnlockedAchievementFromJson(Map<String, dynamic> json) =>
    UnlockedAchievement(
      id: json['id'] as String,
      name: json['name'] as String,
      description: json['description'] as String,
      unlockedAt: json['unlockedAt'] as String,
    );

Map<String, dynamic> _$UnlockedAchievementToJson(
        UnlockedAchievement instance) =>
    <String, dynamic>{
      'id': instance.id,
      'name': instance.name,
      'description': instance.description,
      'unlockedAt': instance.unlockedAt,
    };

Milestone _$MilestoneFromJson(Map<String, dynamic> json) => Milestone(
      threshold: (json['threshold'] as num).toInt(),
      current: (json['current'] as num).toInt(),
    );

Map<String, dynamic> _$MilestoneToJson(Milestone instance) => <String, dynamic>{
      'threshold': instance.threshold,
      'current': instance.current,
    };

ComparativeStats _$ComparativeStatsFromJson(Map<String, dynamic> json) =>
    ComparativeStats(
      userRank: (json['userRank'] as num?)?.toInt(),
      totalUsers: (json['totalUsers'] as num).toInt(),
      percentile: (json['percentile'] as num?)?.toDouble(),
      userXp: (json['userXp'] as num).toInt(),
      comparison: json['comparison'] as String,
    );

Map<String, dynamic> _$ComparativeStatsToJson(ComparativeStats instance) =>
    <String, dynamic>{
      'userRank': instance.userRank,
      'totalUsers': instance.totalUsers,
      'percentile': instance.percentile,
      'userXp': instance.userXp,
      'comparison': instance.comparison,
    };

StudyPatterns _$StudyPatternsFromJson(Map<String, dynamic> json) =>
    StudyPatterns(
      byDayOfWeek: (json['byDayOfWeek'] as Map<String, dynamic>).map(
        (k, e) => MapEntry(k, DayActivity.fromJson(e as Map<String, dynamic>)),
      ),
      peakStudyTime: json['peakStudyTime'] as String,
      averageSessionMinutes: (json['averageSessionMinutes'] as num).toDouble(),
      mostActiveDay: json['mostActiveDay'] as String?,
    );

Map<String, dynamic> _$StudyPatternsToJson(StudyPatterns instance) =>
    <String, dynamic>{
      'byDayOfWeek': instance.byDayOfWeek,
      'peakStudyTime': instance.peakStudyTime,
      'averageSessionMinutes': instance.averageSessionMinutes,
      'mostActiveDay': instance.mostActiveDay,
    };

DayActivity _$DayActivityFromJson(Map<String, dynamic> json) => DayActivity(
      sessions: (json['sessions'] as num).toInt(),
      minutes: (json['minutes'] as num).toInt(),
    );

Map<String, dynamic> _$DayActivityToJson(DayActivity instance) =>
    <String, dynamic>{
      'sessions': instance.sessions,
      'minutes': instance.minutes,
    };

CompleteDashboard _$CompleteDashboardFromJson(Map<String, dynamic> json) =>
    CompleteDashboard(
      overview:
          AnalyticsOverview.fromJson(json['overview'] as Map<String, dynamic>),
      skills: SkillBreakdown.fromJson(json['skills'] as Map<String, dynamic>),
      achievements: AchievementProgress.fromJson(
          json['achievements'] as Map<String, dynamic>),
      patterns:
          StudyPatterns.fromJson(json['patterns'] as Map<String, dynamic>),
      comparison: json['comparison'] == null
          ? null
          : ComparativeStats.fromJson(
              json['comparison'] as Map<String, dynamic>),
    );

Map<String, dynamic> _$CompleteDashboardToJson(CompleteDashboard instance) =>
    <String, dynamic>{
      'overview': instance.overview,
      'skills': instance.skills,
      'achievements': instance.achievements,
      'patterns': instance.patterns,
      'comparison': instance.comparison,
    };
