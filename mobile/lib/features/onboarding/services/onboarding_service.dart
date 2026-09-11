import 'dart:convert';
import 'package:http/http.dart' as http;
import '../../../core/network/api_endpoints.dart';
import '../models/onboarding_state.dart';

class OnboardingException implements Exception {
  final String message;
  OnboardingException(this.message);

  @override
  String toString() => 'OnboardingException: $message';
}

class OnboardingService {
  final http.Client _client;
  final String _baseUrl;

  OnboardingService({
    http.Client? client,
    String? baseUrl,
  })  : _client = client ?? http.Client(),
        _baseUrl = baseUrl ?? ApiEndpoints.baseUrl;

  /// Complete onboarding with user preferences
  Future<void> completeOnboarding(OnboardingCompleteRequest request) async {
    try {
      final response = await _client.post(
        Uri.parse('$_baseUrl/onboarding/complete'),
        headers: {
          'Content-Type': 'application/json',
          // Add auth token if needed
        },
        body: jsonEncode(request.toJson()),
      );

      if (response.statusCode != 200) {
        throw OnboardingException(
          'Failed to complete onboarding: ${response.statusCode}',
        );
      }
    } catch (e) {
      if (e is OnboardingException) rethrow;
      throw OnboardingException('Network error: $e');
    }
  }

  /// Get available languages from backend
  Future<List<Map<String, dynamic>>> getAvailableLanguages() async {
    try {
      final response = await _client.get(
        Uri.parse('$_baseUrl/languages'),
        headers: {
          'Content-Type': 'application/json',
        },
      );

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body) as List;
        return data.cast<Map<String, dynamic>>();
      } else {
        throw OnboardingException(
          'Failed to fetch languages: ${response.statusCode}',
        );
      }
    } catch (e) {
      if (e is OnboardingException) rethrow;
      throw OnboardingException('Network error: $e');
    }
  }
}
