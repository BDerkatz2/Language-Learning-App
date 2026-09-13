import 'dart:io';
import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../network/dio_client.dart';
import '../network/api_endpoints.dart';
import '../models/tone_model.dart';

final toneServiceProvider = Provider<ToneService>((ref) {
  return ToneService(ref.read(dioProvider));
});

class ToneService {
  final Dio _dio;

  ToneService(this._dio);

  /// Get list of all supported tonal languages
  Future<Map<String, dynamic>> getSupportedLanguages() async {
    try {
      final response = await _dio.get(ApiEndpoints.toneSupportedLanguages);

      return {
        'lexical': (response.data['lexical_tonal_languages'] as List)
            .map((e) => ToneLanguage.fromJson(e))
            .toList(),
        'pitch_accent': (response.data['pitch_accent_languages'] as List)
            .map((e) => PitchAccentLanguage.fromJson(e))
            .toList(),
      };
    } on DioException catch (e) {
      throw _handleError(e);
    }
  }

  /// Get detailed tone system information for a language
  Future<ToneSystemInfo> getToneSystemInfo(String languageCode) async {
    try {
      final response = await _dio.get(
        ApiEndpoints.toneSystemInfo(languageCode),
      );
      return ToneSystemInfo.fromJson(response.data);
    } on DioException catch (e) {
      throw _handleError(e);
    }
  }

  /// Detect tones in audio recording
  Future<ToneDetectionResult> detectTones({
    required File audioFile,
    required String language,
    required String referenceText,
    String? expectedTones,
  }) async {
    try {
      final formData = FormData.fromMap({
        'audio_file': await MultipartFile.fromFile(
          audioFile.path,
          filename: audioFile.path.split('/').last,
        ),
        'language': language,
        'reference_text': referenceText,
        if (expectedTones != null) 'expected_tones': expectedTones,
      });

      final response = await _dio.post(
        ApiEndpoints.toneDetect,
        data: formData,
      );

      return ToneDetectionResult.fromJson(response.data);
    } on DioException catch (e) {
      throw _handleError(e);
    }
  }

  /// Compare learner audio with native speaker
  Future<Map<String, dynamic>> compareWithNative({
    required File learnerAudio,
    required File nativeAudio,
    required String language,
    required String referenceText,
  }) async {
    try {
      final formData = FormData.fromMap({
        'learner_audio': await MultipartFile.fromFile(
          learnerAudio.path,
          filename: 'learner_${learnerAudio.path.split('/').last}',
        ),
        'native_audio': await MultipartFile.fromFile(
          nativeAudio.path,
          filename: 'native_${nativeAudio.path.split('/').last}',
        ),
        'language': language,
        'reference_text': referenceText,
      });

      final response = await _dio.post(
        ApiEndpoints.toneCompareNative,
        data: formData,
      );

      return response.data;
    } on DioException catch (e) {
      throw _handleError(e);
    }
  }

  /// Get languages with tone sandhi (contextual tone changes)
  Future<List<Map<String, dynamic>>> getLanguagesWithSandhi() async {
    try {
      final response = await _dio.get(ApiEndpoints.toneLanguagesWithSandhi);
      return List<Map<String, dynamic>>.from(
        response.data['languages_with_sandhi'] ?? [],
      );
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
