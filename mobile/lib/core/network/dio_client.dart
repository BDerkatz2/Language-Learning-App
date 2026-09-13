import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../config/app_config.dart';

final sessionExpiryProvider = StateProvider<int>((ref) => 0);
// Changes whenever explicit authentication or logout supersedes an old request.
int sessionGeneration = 0;
final refreshDioProvider = Provider<Dio>((ref) {
  final dio = Dio(BaseOptions(
      baseUrl: AppConfig.apiBaseUrl + AppConfig.apiVersion,
      connectTimeout: const Duration(seconds: 30),
      receiveTimeout: const Duration(seconds: 30)));
  ref.onDispose(() => dio.close());
  return dio;
});
final dioProvider = Provider<Dio>((ref) {
  final dio = Dio(BaseOptions(
    baseUrl: AppConfig.apiBaseUrl + AppConfig.apiVersion,
    connectTimeout: const Duration(seconds: 30),
    receiveTimeout: const Duration(seconds: 30),
  ));
  final refreshDio = ref.read(refreshDioProvider);
  Future<bool>? refreshing;
  Future<bool> refresh(int generation) async {
    final token = AppConfig.prefs.getString('refresh_token');
    if (token == null) return false;
    try {
      final response = await refreshDio
          .post('/auth/refresh', data: {'refresh_token': token});
      if (generation != sessionGeneration) return false;
      await AppConfig.prefs
          .setString('auth_token', response.data['access_token'] as String);
      if (generation != sessionGeneration) return false;
      await AppConfig.prefs
          .setString('refresh_token', response.data['refresh_token'] as String);
      return generation == sessionGeneration;
    } on DioException catch (e) {
      if (e.response?.statusCode != 401 && e.response?.statusCode != 422)
        rethrow;
      return false;
    }
  }

  dio.interceptors.add(InterceptorsWrapper(
    onRequest: (options, handler) {
      options.extra.putIfAbsent('sessionGeneration', () => sessionGeneration);
      if (!options.path.startsWith('/auth/')) {
        final token = AppConfig.prefs.getString('auth_token');
        if (token != null) options.headers['Authorization'] = 'Bearer $token';
      }
      handler.next(options);
    },
    onError: (error, handler) async {
      final request = error.requestOptions;
      if (error.response?.statusCode != 401 ||
          request.path.startsWith('/auth/')) {
        return handler.next(error);
      }
      final generation = request.extra['sessionGeneration'];
      if (generation != sessionGeneration) return handler.next(error);
      if (request.extra['retried'] != true) {
        try {
          final current = AppConfig.prefs.getString('auth_token');
          bool renewed = current != null &&
              request.headers['Authorization'] != 'Bearer $current';
          if (!renewed) {
            refreshing ??= refresh(sessionGeneration)
                .whenComplete(() => refreshing = null);
            renewed = await refreshing!;
          }
          if (renewed && generation == sessionGeneration) {
            request.extra['retried'] = true;
            return handler.resolve(await dio.fetch(request));
          }
        } on DioException catch (e) {
          return handler.reject(e);
        }
      }
      if (generation == sessionGeneration) {
        ++sessionGeneration;
        await AppConfig.prefs.remove('auth_token');
        await AppConfig.prefs.remove('refresh_token');
        ref.read(sessionExpiryProvider.notifier).state++;
      }
      handler.next(error);
    },
  ));
  ref.onDispose(() {
    dio.close();
  });
  return dio;
});
