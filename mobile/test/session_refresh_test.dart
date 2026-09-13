import 'dart:typed_data';
import 'dart:async';
import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:language_learning_app/core/config/app_config.dart';
import 'package:language_learning_app/core/network/dio_client.dart';

class Adapter implements HttpClientAdapter {
  Adapter(this.respond);
  final Future<ResponseBody> Function(RequestOptions) respond;
  @override
  Future<ResponseBody> fetch(RequestOptions options, Stream<Uint8List>? stream,
          Future<void>? cancel) =>
      respond(options);
  @override
  void close({bool force = false}) {}
}

ResponseBody response(int status, String data) =>
    ResponseBody.fromString(data, status, headers: {
      Headers.contentTypeHeader: [Headers.jsonContentType]
    });
void main() {
  setUp(() async {
    SharedPreferences.setMockInitialValues(
        {'auth_token': 'old', 'refresh_token': 'refresh'});
    AppConfig.prefs = await SharedPreferences.getInstance();
    sessionGeneration = 0;
  });
  test('concurrent unauthorized requests share refresh and save both tokens',
      () async {
    var refreshes = 0;
    final refresh = Dio()
      ..httpClientAdapter = Adapter((options) async {
        refreshes++;
        expect(options.data, {'refresh_token': 'refresh'});
        await Future<void>.delayed(const Duration(milliseconds: 10));
        return response(
            200, '{"access_token":"new","refresh_token":"rotated"}');
      });
    final container = ProviderContainer(
        overrides: [refreshDioProvider.overrideWithValue(refresh)]);
    addTearDown(container.dispose);
    final dio = container.read(dioProvider);
    dio.httpClientAdapter = Adapter((options) async => response(
        options.headers['Authorization'] == 'Bearer new' ? 200 : 401, '{}'));
    final results =
        await Future.wait([dio.get('/users/me'), dio.get('/users/me')]);
    expect(results.every((r) => r.statusCode == 200), isTrue);
    expect(refreshes, 1);
    expect(AppConfig.prefs.getString('refresh_token'), 'rotated');
  });
  test('logout during refresh cannot save late tokens', () async {
    final pending = Completer<ResponseBody>();
    final started = Completer<void>();
    final refresh = Dio()
      ..httpClientAdapter = Adapter((_) {
        started.complete();
        return pending.future;
      });
    final container = ProviderContainer(
        overrides: [refreshDioProvider.overrideWithValue(refresh)]);
    addTearDown(container.dispose);
    final dio = container.read(dioProvider);
    dio.httpClientAdapter = Adapter((_) async => response(401, '{}'));
    final request =
        expectLater(dio.get('/users/me'), throwsA(isA<DioException>()));
    await started.future;
    ++sessionGeneration;
    await AppConfig.prefs.remove('auth_token');
    await AppConfig.prefs.remove('refresh_token');
    pending.complete(
        response(200, '{"access_token":"late","refresh_token":"late"}'));
    await request;
    expect(AppConfig.prefs.getString('auth_token'), isNull);
    expect(AppConfig.prefs.getString('refresh_token'), isNull);
  });
  test('persistent unauthorized stops after one retry and expires session',
      () async {
    var requests = 0;
    final refresh = Dio()
      ..httpClientAdapter = Adapter((_) async =>
          response(200, '{"access_token":"new","refresh_token":"rotated"}'));
    final container = ProviderContainer(
        overrides: [refreshDioProvider.overrideWithValue(refresh)]);
    addTearDown(container.dispose);
    final dio = container.read(dioProvider);
    dio.httpClientAdapter = Adapter((_) async {
      requests++;
      return response(401, '{}');
    });
    await expectLater(dio.get('/users/me'), throwsA(isA<DioException>()));
    expect(requests, 2);
    expect(AppConfig.prefs.getString('auth_token'), isNull);
    expect(container.read(sessionExpiryProvider), 1);
  });
}
