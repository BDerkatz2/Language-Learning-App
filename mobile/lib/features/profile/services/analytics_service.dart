/// Analytics service for fetching learning progress and statistics
library;

import 'package:dio/dio.dart';
import '../models/analytics.dart';
import '../../../core/network/api_endpoints.dart';

class AnalyticsService {
  final Dio _dio;
  final String baseUrl;

  AnalyticsService({
    required this.baseUrl,
    Dio? dio,
  }) : _dio = dio ?? Dio();

  /// Get comprehensive analytics overview
  Future<AnalyticsOverview> getOverview() async {
    try {
      final response =
          await _dio.get('$baseUrl${ApiEndpoints.analyticsOverview}');
      return AnalyticsOverview.fromJson(response.data);
    } catch (e) {
      throw AnalyticsException('Failed to fetch analytics overview: $e');
    }
  }

  /// Get progress breakdown by language
  Future<List<LanguageProgress>> getProgressByLanguage() async {
    try {
      final response =
          await _dio.get('$baseUrl${ApiEndpoints.analyticsbyLanguage}');
      return (response.data['languages'] as List)
          .map((json) => LanguageProgress.fromJson(json))
          .toList();
    } catch (e) {
      throw AnalyticsException('Failed to fetch language progress: $e');
    }
  }

  /// Get activity history for the specified number of days
  Future<ActivityHistory> getActivityHistory({int days = 30}) async {
    try {
      final response = await _dio.get(
        '$baseUrl${ApiEndpoints.analyticsActivityHistory}',
        queryParameters: {'days': days},
      );
      return ActivityHistory.fromJson(response.data);
    } catch (e) {
      throw AnalyticsException('Failed to fetch activity history: $e');
    }
  }

  /// Get skill breakdown (speaking, writing, vocabulary)
  Future<SkillBreakdown> getSkillBreakdown() async {
    try {
      final response =
          await _dio.get('$baseUrl${ApiEndpoints.analyticsSkills}');
      return SkillBreakdown.fromJson(response.data);
    } catch (e) {
      throw AnalyticsException('Failed to fetch skill breakdown: $e');
    }
  }

  /// Get achievement progress and unlocked achievements
  Future<AchievementProgress> getAchievementProgress() async {
    try {
      final response =
          await _dio.get('$baseUrl${ApiEndpoints.analyticsAchievements}');
      return AchievementProgress.fromJson(response.data);
    } catch (e) {
      throw AnalyticsException('Failed to fetch achievement progress: $e');
    }
  }

  /// Get comparative stats against other learners
  Future<ComparativeStats> getComparativeStats(String language) async {
    try {
      final response = await _dio.get(
        '$baseUrl${ApiEndpoints.analyticsCompare}',
        queryParameters: {'language': language},
      );
      return ComparativeStats.fromJson(response.data);
    } catch (e) {
      throw AnalyticsException('Failed to fetch comparative stats: $e');
    }
  }

  /// Get study patterns and habits
  Future<StudyPatterns> getStudyPatterns() async {
    try {
      final response =
          await _dio.get('$baseUrl${ApiEndpoints.analyticsPatterns}');
      return StudyPatterns.fromJson(response.data);
    } catch (e) {
      throw AnalyticsException('Failed to fetch study patterns: $e');
    }
  }

  /// Get complete dashboard data in a single request
  Future<CompleteDashboard> getCompleteDashboard({String? language}) async {
    try {
      final queryParams = language != null ? {'language': language} : null;
      final response = await _dio.get(
        '$baseUrl${ApiEndpoints.analyticsDashboard}',
        queryParameters: queryParams,
      );
      return CompleteDashboard.fromJson(response.data);
    } catch (e) {
      throw AnalyticsException('Failed to fetch complete dashboard: $e');
    }
  }
}

class AnalyticsException implements Exception {
  final String message;

  AnalyticsException(this.message);

  @override
  String toString() => message;
}
