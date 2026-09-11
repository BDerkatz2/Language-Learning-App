import 'package:flutter/foundation.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:hive_flutter/hive_flutter.dart';

class AppConfig {
  static late SharedPreferences prefs;

  // API Configuration
  static const String apiBaseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'http://localhost:8000',
  );

  static const String apiVersion = '/api/v1';

  // Azure Speech Services
  static const String azureSpeechKey = String.fromEnvironment('AZURE_SPEECH_KEY');
  static const String azureSpeechRegion = String.fromEnvironment('AZURE_SPEECH_REGION');

  // Amplitude
  static const String amplitudeApiKey = String.fromEnvironment('AMPLITUDE_API_KEY');

  // RevenueCat
  static const String revenueCatApiKey = String.fromEnvironment('REVENUECAT_API_KEY');

  static Future<void> initialize() async {
    // Initialize local storage
    prefs = await SharedPreferences.getInstance();

    // Initialize Hive
    await Hive.initFlutter();

    if (kDebugMode) {
      print('App Config initialized');
      print('API Base URL: $apiBaseUrl');
    }
  }
}
