import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../models/user_model.dart';
import '../services/auth_service.dart';
import '../network/dio_client.dart';

final authStateProvider =
    StateNotifierProvider<AuthStateNotifier, AuthState>((ref) {
  final notifier = AuthStateNotifier(ref.read(authServiceProvider));
  ref.listen<int>(
      sessionExpiryProvider, (_, next) => notifier.sessionExpired());
  return notifier;
});

class AuthState {
  final bool isAuthenticated;
  final bool isLoading;
  final bool isInitializing;
  final UserModel? user;
  final String? error;
  AuthState(
      {this.isAuthenticated = false,
      this.isLoading = false,
      this.isInitializing = false,
      this.user,
      this.error});
}

class AuthStateNotifier extends StateNotifier<AuthState> {
  final AuthService _authService;
  int _operation = 0;
  AuthStateNotifier(this._authService)
      : super(AuthState(isInitializing: true)) {
    checkAuthStatus();
  }
  Future<void> checkAuthStatus() async {
    final operation = ++_operation;
    if (!_authService.isLoggedIn()) {
      state = AuthState();
      return;
    }
    try {
      final user = await _authService.getCurrentUser();
      if (mounted && operation == _operation) {
        state = AuthState(isAuthenticated: true, user: user);
      }
    } catch (_) {
      if (mounted && operation == _operation) {
        state = AuthState(
            error: 'Could not restore your session. Please sign in again.');
      }
    }
  }

  Future<void> _authenticate(Future<void> Function() action) async {
    if (state.isLoading) return;
    final operation = ++_operation;
    state = AuthState(isLoading: true);
    try {
      await action();
      if (!mounted || operation != _operation) return;
      final user = await _authService.getCurrentUser();
      if (mounted && operation == _operation) {
        state = AuthState(isAuthenticated: true, user: user);
      }
    } catch (e) {
      if (mounted && operation == _operation)
        state = AuthState(error: e.toString());
    }
  }

  Future<void> login({required String email, required String password}) =>
      _authenticate(() async {
        await _authService.login(email: email, password: password);
      });
  Future<void> register(
          {required String email,
          required String password,
          required String nativeLanguage,
          List<String>? targetLanguages}) =>
      _authenticate(() async {
        await _authService.register(
            email: email,
            password: password,
            nativeLanguage: nativeLanguage,
            targetLanguages: targetLanguages);
      });
  void sessionExpired() {
    ++_operation;
    state = AuthState(error: 'Your session expired. Please sign in again.');
  }

  Future<void> logout() async {
    ++_operation;
    state = AuthState(isLoading: true);
    await _authService.logout();
    if (mounted) state = AuthState();
  }
}

final currentUserProvider =
    Provider<UserModel?>((ref) => ref.watch(authStateProvider).user);
final isAuthenticatedProvider =
    Provider<bool>((ref) => ref.watch(authStateProvider).isAuthenticated);
