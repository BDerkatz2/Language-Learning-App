import 'dart:async';
import 'package:dio/dio.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:language_learning_app/core/models/user_model.dart';
import 'package:language_learning_app/core/providers/auth_provider.dart';
import 'package:language_learning_app/core/services/auth_service.dart';

class FakeAuthService extends AuthService {
  FakeAuthService({this.hasSession = false}) : super(Dio());

  bool hasSession;
  bool rejectLogin = false;
  bool loggedOut = false;
  Completer<UserModel>? pendingUser;

  final user = UserModel(
    id: 'learner-1',
    email: 'learner@example.com',
    nativeLanguage: 'en',
    targetLanguages: ['es'],
    isActive: true,
    isPremium: false,
    createdAt: DateTime.utc(2026),
  );

  @override
  bool isLoggedIn() => hasSession;

  @override
  Future<UserModel> getCurrentUser() async =>
      pendingUser == null ? user : await pendingUser!.future;

  @override
  Future<AuthTokens> login({
    required String email,
    required String password,
  }) async {
    if (rejectLogin) throw 'Invalid credentials';
    return AuthTokens(
      accessToken: 'test-access',
      refreshToken: 'test-refresh',
      tokenType: 'bearer',
    );
  }

  @override
  Future<void> logout() async {
    loggedOut = true;
    hasSession = false;
  }
}

void main() {
  test('late restoration cannot undo logout', () async {
    final service = FakeAuthService(hasSession: true)
      ..pendingUser = Completer<UserModel>();
    final notifier = AuthStateNotifier(service);
    addTearDown(notifier.dispose);
    expect(notifier.state.isInitializing, isTrue);
    await notifier.logout();
    service.pendingUser!.complete(service.user);
    await Future<void>.delayed(Duration.zero);
    expect(notifier.state.isAuthenticated, isFalse);
    expect(notifier.state.user, isNull);
  });
  test('restores the learner from an existing service session', () async {
    final service = FakeAuthService(hasSession: true);
    final notifier = AuthStateNotifier(service);
    addTearDown(notifier.dispose);
    await Future<void>.delayed(Duration.zero);
    expect(notifier.state.isAuthenticated, isTrue);
    expect(notifier.state.user?.id, service.user.id);
  });

  test('invalid credentials leave a signed-out learner with an error',
      () async {
    final service = FakeAuthService()..rejectLogin = true;
    final notifier = AuthStateNotifier(service);
    addTearDown(notifier.dispose);
    await notifier.login(email: 'learner@example.com', password: 'wrong');
    expect(notifier.state.isAuthenticated, isFalse);
    expect(notifier.state.user, isNull);
    expect(notifier.state.isLoading, isFalse);
    expect(notifier.state.error, contains('Invalid credentials'));
  });

  test('logout clears the authenticated learner and calls the service',
      () async {
    final service = FakeAuthService();
    final notifier = AuthStateNotifier(service);
    addTearDown(notifier.dispose);
    await notifier.login(email: 'learner@example.com', password: 'password');
    expect(notifier.state.isAuthenticated, isTrue);
    await notifier.logout();
    expect(service.loggedOut, isTrue);
    expect(notifier.state.isAuthenticated, isFalse);
    expect(notifier.state.user, isNull);
  });
}
