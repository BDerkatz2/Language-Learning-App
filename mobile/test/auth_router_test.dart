import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:language_learning_app/core/router/app_router.dart';
import 'package:language_learning_app/core/services/auth_service.dart';
import 'auth_provider_test.dart' show FakeAuthService;

void main() {
  testWidgets('real provider gates home, rejects bad login, signs in and out',
      (tester) async {
    final service = FakeAuthService()..rejectLogin = true;
    await tester.pumpWidget(ProviderScope(
        overrides: [authServiceProvider.overrideWithValue(service)],
        child: const MaterialApp(home: AppRouter())));
    await tester.pumpAndSettle();
    expect(find.text('Welcome Back!'), findsOneWidget);
    expect(find.text('Dashboard Content'), findsNothing);
    await tester.enterText(find.byType(TextField).at(0), 'learner@example.com');
    await tester.enterText(find.byType(TextField).at(1), 'password');
    await tester.tap(find.text('Sign In'));
    await tester.pumpAndSettle();
    expect(find.textContaining('Invalid credentials'), findsOneWidget);
    service.rejectLogin = false;
    await tester.tap(find.text('Sign In'));
    await tester.pumpAndSettle();
    expect(find.text('Dashboard Content'), findsOneWidget);
    await tester.tap(find.byTooltip('Sign out'));
    await tester.pumpAndSettle();
    expect(find.text('Welcome Back!'), findsOneWidget);
    expect(find.text('Dashboard Content'), findsNothing);
  });
}
