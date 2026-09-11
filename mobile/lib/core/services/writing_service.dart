import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../network/dio_client.dart';
import '../network/api_endpoints.dart';
import '../models/writing_model.dart';

final writingServiceProvider = Provider<WritingService>((ref) {
  return WritingService(ref.read(dioProvider));
});

class WritingService {
  final Dio _dio;

  WritingService(this._dio);

  /// Analyze writing with comprehensive feedback
  Future<WritingAnalysisResult> analyzeWriting({
    required String text,
    required String language,
    String? focus,
  }) async {
    try {
      final response = await _dio.post(
        ApiEndpoints.writingAnalyze,
        data: {
          'text': text,
          'language': language,
          if (focus != null) 'focus': focus,
        },
      );

      return WritingAnalysisResult.fromJson(response.data);
    } on DioException catch (e) {
      throw _handleError(e);
    }
  }

  /// Get focused writing suggestions
  Future<Map<String, dynamic>> getSuggestions({
    required String text,
    required String language,
    String? focus,
  }) async {
    try {
      final response = await _dio.post(
        ApiEndpoints.writingSuggestions,
        data: {
          'text': text,
          'language': language,
          if (focus != null) 'focus': focus,
        },
      );

      return response.data;
    } on DioException catch (e) {
      throw _handleError(e);
    }
  }

  /// Compare learner translation with reference
  Future<Map<String, dynamic>> compareTranslation({
    required String learnerTranslation,
    required String referenceTranslation,
    required String sourceLanguage,
    required String targetLanguage,
  }) async {
    try {
      final response = await _dio.post(
        ApiEndpoints.writingCompareTranslation,
        data: {
          'learner_translation': learnerTranslation,
          'reference_translation': referenceTranslation,
          'source_language': sourceLanguage,
          'target_language': targetLanguage,
        },
      );

      return response.data;
    } on DioException catch (e) {
      throw _handleError(e);
    }
  }

  /// Get writing submission history
  Future<List<Map<String, dynamic>>> getHistory({
    int limit = 20,
    String? language,
  }) async {
    try {
      final response = await _dio.get(
        ApiEndpoints.writingHistory,
        queryParameters: {
          'limit': limit,
          if (language != null) 'language': language,
        },
      );

      return List<Map<String, dynamic>>.from(response.data ?? []);
    } on DioException catch (e) {
      throw _handleError(e);
    }
  }

  /// Get writing statistics
  Future<WritingStats> getStats({String? language}) async {
    try {
      final response = await _dio.get(
        ApiEndpoints.writingStats,
        queryParameters: {
          if (language != null) 'language': language,
        },
      );

      return WritingStats.fromJson(response.data);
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
