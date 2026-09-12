import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../config/app_config.dart';
import '../network/dio_client.dart';
import '../network/api_endpoints.dart';
import '../models/user_model.dart';

final authServiceProvider = Provider<AuthService>((ref) {
  return AuthService(ref.read(dioProvider));
});

class AuthService {
  final Dio _dio;

  AuthService(this._dio);

  Future<AuthTokens> register({
    required String email,
    required String password,
    required String nativeLanguage,
    List<String>? targetLanguages,
  }) async {
    try {
      final response = await _dio.post(
        ApiEndpoints.register,
        data: {
          'email': email,
          'password': password,
          'native_language': nativeLanguage,
          'target_languages': targetLanguages ?? [],
        },
      );

      // Registration returns user data, need to login to get tokens
      return await login(email: email, password: password);
    } on DioException catch (e) {
      throw _handleError(e);
    }
  }

  Future<AuthTokens> login({
    required String email,
    required String password,
  }) async {
    try {
      final response = await _dio.post(
        ApiEndpoints.login,
        data: {
          'username': email,
          'password': password,
        },
        options: Options(
          contentType: Headers.formUrlEncodedContentType,
        ),
      );

      final tokens = AuthTokens.fromJson(response.data);

      // Save tokens to local storage
      await AppConfig.prefs.setString('auth_token', tokens.accessToken);
      await AppConfig.prefs.setString('refresh_token', tokens.refreshToken);

      return tokens;
    } on DioException catch (e) {
      throw _handleError(e);
    }
  }

  Future<UserModel> getCurrentUser() async {
    try {
      final response = await _dio.get(ApiEndpoints.me);
      return UserModel.fromJson(response.data);
    } on DioException catch (e) {
      throw _handleError(e);
    }
  }

  Future<void> logout() async {
    try {
      await _dio.post(ApiEndpoints.logout);
    } catch (e) {
      // Logout error doesn't matter much
      print('Logout error: $e');
    } finally {
      // Always clear local tokens
      await AppConfig.prefs.remove('auth_token');
      await AppConfig.prefs.remove('refresh_token');
    }
  }

  Future<AuthTokens> refreshToken(String refreshToken) async {
    try {
      final response = await _dio.post(
        ApiEndpoints.refreshToken,
        data: {'refresh_token': refreshToken},
      );

      final tokens = AuthTokens.fromJson(response.data);

      // Save new tokens
      await AppConfig.prefs.setString('auth_token', tokens.accessToken);
      await AppConfig.prefs.setString('refresh_token', tokens.refreshToken);

      return tokens;
    } on DioException catch (e) {
      throw _handleError(e);
    }
  }

  bool isLoggedIn() {
    return AppConfig.prefs.getString('auth_token') != null;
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
