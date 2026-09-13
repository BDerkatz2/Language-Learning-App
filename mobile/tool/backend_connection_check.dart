// Test script to verify mobile-backend connectivity
// Run this from the mobile directory

import 'dart:convert';
import 'package:http/http.dart' as http;

void main() async {
  print('🧪 Testing Mobile-Backend Connection\n');
  print('============================================================');

  const baseUrl = 'http://localhost:8000/api/v1'; // Windows/macOS localhost
  // For Android emulator use: http://10.0.2.2:8000/api/v1
  // For iOS simulator use: http://localhost:8000/api/v1
  // For physical device use: http://<YOUR_IP>:8000/api/v1

  var passed = 0;
  var failed = 0;

  // Test 1: Health check via docs
  print('\n📋 Test 1: API Documentation Endpoint');
  try {
    final response = await http.get(Uri.parse('http://localhost:8000/docs'));
    if (response.statusCode == 200) {
      print('✅ PASSED - API docs accessible');
      passed++;
    } else {
      print('❌ FAILED - Status: ${response.statusCode}');
      failed++;
    }
  } catch (e) {
    print('❌ FAILED - Error: $e');
    failed++;
  }

  // Test 2: Register user
  print('\n📋 Test 2: User Registration');
  String? accessToken;
  try {
    final response = await http.post(
      Uri.parse('$baseUrl/auth/register'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({
        'email': 'mobile_test@example.com',
        'password': 'MobileTest123!',
        'native_language': 'en',
        'target_languages': ['zh-CN', 'th-TH']
      }),
    );

    if (response.statusCode == 200 || response.statusCode == 400) {
      // 400 means user already exists, which is fine
      print('✅ PASSED - Registration endpoint working');
      passed++;
    } else {
      print('❌ FAILED - Status: ${response.statusCode}');
      print('Response: ${response.body}');
      failed++;
    }
  } catch (e) {
    print('❌ FAILED - Error: $e');
    failed++;
  }

  // Test 3: Login
  print('\n📋 Test 3: User Login');
  try {
    final response = await http.post(
      Uri.parse('$baseUrl/auth/login'),
      headers: {'Content-Type': 'application/x-www-form-urlencoded'},
      body: 'username=mobile_test@example.com&password=MobileTest123!',
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      accessToken = data['access_token'];
      print('✅ PASSED - Login successful');
      print('   Token: ${accessToken!.substring(0, 20)}...');
      passed++;
    } else {
      print('❌ FAILED - Status: ${response.statusCode}');
      print('Response: ${response.body}');
      failed++;
    }
  } catch (e) {
    print('❌ FAILED - Error: $e');
    failed++;
  }

  if (accessToken == null) {
    print('\n⚠️ No access token - skipping authenticated tests');
    printSummary(passed, failed);
    return;
  }

  final authHeaders = {
    'Content-Type': 'application/json',
    'Authorization': 'Bearer $accessToken',
  };

  // Test 4: Get supported tone languages
  print('\n📋 Test 4: Get Supported Tone Languages');
  try {
    final response = await http.get(
      Uri.parse('$baseUrl/tone/supported-languages'),
      headers: authHeaders,
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      final lexical = data['lexical_tonal_languages'].length;
      final pitchAccent = data['pitch_accent_languages'].length;
      print(
          '✅ PASSED - Found $lexical lexical + $pitchAccent pitch accent languages');
      passed++;
    } else {
      print('❌ FAILED - Status: ${response.statusCode}');
      failed++;
    }
  } catch (e) {
    print('❌ FAILED - Error: $e');
    failed++;
  }

  // Test 5: Get tone system info
  print('\n📋 Test 5: Get Tone System Info (Mandarin)');
  try {
    final response = await http.get(
      Uri.parse('$baseUrl/tone/system-info/zh-CN'),
      headers: authHeaders,
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      print('✅ PASSED - ${data['language']}');
      print(
          '   Type: ${data['type']}, Tones: ${data['complexity']['number_of_tones']}');
      passed++;
    } else {
      print('❌ FAILED - Status: ${response.statusCode}');
      failed++;
    }
  } catch (e) {
    print('❌ FAILED - Error: $e');
    failed++;
  }

  // Test 6: Get gamification stats
  print('\n📋 Test 6: Get Gamification Stats');
  try {
    final response = await http.get(
      Uri.parse('$baseUrl/gamification/stats'),
      headers: authHeaders,
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      print('✅ PASSED - Level: ${data['level']}, XP: ${data['total_xp']}');
      passed++;
    } else {
      print('❌ FAILED - Status: ${response.statusCode}');
      failed++;
    }
  } catch (e) {
    print('❌ FAILED - Error: $e');
    failed++;
  }

  // Test 7: Record daily login
  print('\n📋 Test 7: Record Daily Login');
  try {
    final response = await http.post(
      Uri.parse('$baseUrl/gamification/daily-login'),
      headers: authHeaders,
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      print(
          '✅ PASSED - XP awarded: ${data['xp_awarded']}, Streak: ${data['streak_days']}');
      passed++;
    } else {
      print('❌ FAILED - Status: ${response.statusCode}');
      failed++;
    }
  } catch (e) {
    print('❌ FAILED - Error: $e');
    failed++;
  }

  // Test 8: Get available languages
  print('\n📋 Test 8: Get Content Languages');
  try {
    final response = await http.get(
      Uri.parse('$baseUrl/content/languages'),
      headers: authHeaders,
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      print('✅ PASSED - ${data['total']} languages available');
      passed++;
    } else {
      print('❌ FAILED - Status: ${response.statusCode}');
      failed++;
    }
  } catch (e) {
    print('❌ FAILED - Error: $e');
    failed++;
  }

  printSummary(passed, failed);
}

void printSummary(int passed, int failed) {
  print('\n============================================================');
  print('📊 TEST SUMMARY');
  print('============================================================');
  print('Total: $passed/${passed + failed} tests passed');

  if (failed == 0) {
    print('🎉 ALL TESTS PASSED!');
    print('\n✨ Mobile app can successfully connect to backend!');
  } else {
    print('⚠️ $failed test(s) failed');
    print('\n💡 Troubleshooting:');
    print('   1. Make sure backend is running: docker-compose ps');
    print('   2. For Android emulator, use: http://10.0.2.2:8000');
    print('   3. For iOS simulator, use: http://localhost:8000');
    print('   4. For physical device, use your computer\'s IP address');
  }
  print('============================================================');
}
