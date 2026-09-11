import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../network/dio_client.dart';
import '../network/api_endpoints.dart';
import '../models/gamification_model.dart';

final gamificationServiceProvider = Provider<GamificationService>((ref) {
  return GamificationService(ref.read(dioProvider));
});

class GamificationService {
  final Dio _dio;

  GamificationService(this._dio);

  /// Award XP for completing an activity
  Future<XpAwardResult> awardXp({
    required String activity,
    Map<String, dynamic>? metadata,
  }) async {
    try {
      final response = await _dio.post(
        ApiEndpoints.gamificationAwardXp,
        data: {
          'activity': activity,
          if (metadata != null) 'metadata': metadata,
        },
      );

      return XpAwardResult.fromJson(response.data);
    } on DioException catch (e) {
      throw _handleError(e);
    }
  }

  /// Get user gamification statistics
  Future<GamificationStats> getStats() async {
    try {
      final response = await _dio.get(ApiEndpoints.gamificationStats);
      return GamificationStats.fromJson(response.data);
    } on DioException catch (e) {
      throw _handleError(e);
    }
  }

  /// Get user achievements
  Future<List<Achievement>> getAchievements({bool unlockedOnly = false}) async {
    try {
      final response = await _dio.get(
        ApiEndpoints.gamificationAchievements,
        queryParameters: {'unlocked_only': unlockedOnly},
      );

      return (response.data as List)
          .map((e) => Achievement.fromJson(e))
          .toList();
    } on DioException catch (e) {
      throw _handleError(e);
    }
  }

  /// Get current streak information
  Future<StreakInfo> getStreak() async {
    try {
      final response = await _dio.get(ApiEndpoints.gamificationStreak);
      return StreakInfo.fromJson(response.data);
    } on DioException catch (e) {
      throw _handleError(e);
    }
  }

  /// Get leaderboard
  Future<List<LeaderboardEntry>> getLeaderboard({
    String scope = 'global',
    String timeframe = 'weekly',
    int limit = 50,
  }) async {
    try {
      final response = await _dio.get(
        ApiEndpoints.gamificationLeaderboard,
        queryParameters: {
          'scope': scope,
          'timeframe': timeframe,
          'limit': limit,
        },
      );

      return (response.data['leaderboard'] as List)
          .map((e) => LeaderboardEntry.fromJson(e))
          .toList();
    } on DioException catch (e) {
      throw _handleError(e);
    }
  }

  /// Get level progression information
  Future<Map<String, dynamic>> getLevelInfo() async {
    try {
      final response = await _dio.get(ApiEndpoints.gamificationLevelInfo);
      return response.data;
    } on DioException catch (e) {
      throw _handleError(e);
    }
  }

  /// Record daily login
  Future<XpAwardResult> recordDailyLogin() async {
    try {
      final response = await _dio.post(ApiEndpoints.gamificationDailyLogin);
      return XpAwardResult.fromJson(response.data);
    } on DioException catch (e) {
      throw _handleError(e);
    }
  }

  String _handleError(DioException e) {
    if (e.response != null) {
      final data = e.response!.data;
      if (data is Map && data.containsKey('detail')) {
        return data['detail'].toString();
      }
      return 'Request failed with status: ${e.response!.statusCode}';
    }
    return 'Network error: ${e.message}';
  }
}
