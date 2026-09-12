import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../config/app_config.dart';

final dioProvider = Provider<Dio>((ref) {
  final dio = Dio(
    BaseOptions(
      baseUrl: AppConfig.apiBaseUrl + AppConfig.apiVersion,
      connectTimeout: const Duration(seconds: 30),
      receiveTimeout: const Duration(seconds: 30),
      headers: {
        'Content-Type': 'application/json',
        'Accept': 'application/json',
      },
    ),
  );

  // Add interceptors
  dio.interceptors.add(
    InterceptorsWrapper(
      onRequest: (options, handler) async {
        // Add auth token if available
        final token = AppConfig.prefs.getString('auth_token');
        if (token != null) {
          options.headers['Authorization'] = 'Bearer $token';
        }
        return handler.next(options);
      },
      onResponse: (response, handler) {
        // Log successful responses in debug mode
        print(
            'API Response: ${response.statusCode} - ${response.requestOptions.path}');
        return handler.next(response);
      },
      onError: (error, handler) async {
        // Handle errors globally
        print('API Error: ${error.response?.statusCode} - ${error.message}');

        // Handle 401 Unauthorized - token expired
        if (error.response?.statusCode == 401) {
          // Try to refresh token
          final refreshToken = AppConfig.prefs.getString('refresh_token');
          if (refreshToken != null) {
            try {
              final refreshDio = Dio(BaseOptions(
                baseUrl: AppConfig.apiBaseUrl + AppConfig.apiVersion,
              ));

              final response = await refreshDio.post(
                '/auth/refresh',
                data: {'refresh_token': refreshToken},
              );

              final newToken = response.data['access_token'];
              await AppConfig.prefs.setString('auth_token', newToken);

              // Retry original request with new token
              error.requestOptions.headers['Authorization'] =
                  'Bearer $newToken';
              return handler.resolve(await dio.fetch(error.requestOptions));
            } catch (e) {
              // Refresh failed, clear tokens and force re-login
              await AppConfig.prefs.remove('auth_token');
              await AppConfig.prefs.remove('refresh_token');
            }
          }
        }

        return handler.next(error);
      },
    ),
  );

  return dio;
});
