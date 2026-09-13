import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:firebase_core/firebase_core.dart';
import 'core/config/app_config.dart';
import 'core/router/app_router.dart';
import 'core/config/firebase_config.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();

  // Initialize Firebase
  await Firebase.initializeApp(
    options: FirebaseConfig.options,
  );

  // Initialize app configuration
  await AppConfig.initialize();

  runApp(
    const ProviderScope(
      child: LanguageLearningApp(),
    ),
  );
}

class LanguageLearningApp extends ConsumerWidget {
  const LanguageLearningApp({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    return const MaterialApp(
      title: 'Language Learning App',
      home: AppRouter(),
      debugShowCheckedModeBanner: false,
    );
  }
}
