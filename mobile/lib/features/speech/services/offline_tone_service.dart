import 'package:hive/hive.dart';
import '../models/tone_progress_model.dart';
import 'dart:io';
import 'package:path_provider/path_provider.dart';

class OfflineToneService {
  static const String _progressBoxName = 'tone_progress';
  static const String _cacheBoxName = 'tone_cache';

  late Box<ToneProgressModel> _progressBox;
  late Box<Map<dynamic, dynamic>> _cacheBox;
  bool _initialized = false;

  Future<void> initialize() async {
    if (_initialized) return;

    _progressBox = await Hive.openBox<ToneProgressModel>(_progressBoxName);
    _cacheBox = await Hive.openBox<Map>(_cacheBoxName);
    _initialized = true;
  }

  // Progress tracking
  Future<ToneProgressModel?> getProgress(
      String userId, String phrase, String language) async {
    await initialize();
    final key = _generateKey(userId, phrase, language);
    return _progressBox.get(key);
  }

  Future<void> saveProgress(ToneProgressModel progress) async {
    await initialize();
    final key =
        _generateKey(progress.userId, progress.phrase, progress.language);
    await _progressBox.put(key, progress);
  }

  Future<void> addAttempt({
    required String userId,
    required String phrase,
    required String language,
    required double score,
    required Map<String, dynamic> analysis,
    String? audioPath,
  }) async {
    await initialize();

    final key = _generateKey(userId, phrase, language);
    var progress = _progressBox.get(key);

    final attempt = ToneAttempt(
      timestamp: DateTime.now(),
      score: score,
      analysis: analysis,
      audioPath: audioPath,
    );

    if (progress == null) {
      progress = ToneProgressModel(
        userId: userId,
        language: language,
        phrase: phrase,
        firstAttempt: DateTime.now(),
        lastAttempt: DateTime.now(),
      );
    }

    progress.addAttempt(attempt);
    await _progressBox.put(key, progress);
  }

  Future<List<ToneProgressModel>> getAllProgress(String userId) async {
    await initialize();
    return _progressBox.values
        .where((progress) => progress.userId == userId)
        .toList()
      ..sort((a, b) => b.lastAttempt.compareTo(a.lastAttempt));
  }

  Future<List<ToneProgressModel>> getProgressByLanguage(
    String userId,
    String language,
  ) async {
    await initialize();
    return _progressBox.values
        .where((progress) =>
            progress.userId == userId && progress.language == language)
        .toList()
      ..sort((a, b) => b.lastAttempt.compareTo(a.lastAttempt));
  }

  // Caching
  Future<void> cacheAnalysis(
    String phrase,
    String language,
    Map<String, dynamic> analysis,
  ) async {
    await initialize();
    final key = 'analysis_${phrase}_$language';
    await _cacheBox.put(key, analysis);
  }

  Future<Map<String, dynamic>?> getCachedAnalysis(
    String phrase,
    String language,
  ) async {
    await initialize();
    final key = 'analysis_${phrase}_$language';
    final cached = _cacheBox.get(key);
    return cached?.cast<String, dynamic>();
  }

  Future<void> cacheAudioFile(
    String phrase,
    String language,
    File audioFile,
  ) async {
    final dir = await getApplicationDocumentsDirectory();
    final cacheDir = Directory('${dir.path}/audio_cache');
    if (!await cacheDir.exists()) {
      await cacheDir.create(recursive: true);
    }

    final cachedPath = '${cacheDir.path}/${phrase}_$language.wav';
    await audioFile.copy(cachedPath);
  }

  Future<File?> getCachedAudioFile(String phrase, String language) async {
    final dir = await getApplicationDocumentsDirectory();
    final cachedPath = '${dir.path}/audio_cache/${phrase}_$language.wav';
    final file = File(cachedPath);

    if (await file.exists()) {
      return file;
    }
    return null;
  }

  // Statistics
  Future<Map<String, dynamic>> getUserStatistics(String userId) async {
    await initialize();
    final allProgress = await getAllProgress(userId);

    if (allProgress.isEmpty) {
      return {
        'totalAttempts': 0,
        'averageScore': 0.0,
        'bestScore': 0.0,
        'totalPhrases': 0,
        'languagesStudied': <String>[],
      };
    }

    final totalAttempts = allProgress.fold<int>(
      0,
      (sum, progress) => sum + progress.attemptCount,
    );

    final allScores = allProgress
        .expand((progress) => progress.attempts)
        .map((attempt) => attempt.score)
        .toList();

    final averageScore = allScores.isEmpty
        ? 0.0
        : allScores.reduce((a, b) => a + b) / allScores.length;

    final bestScore =
        allScores.isEmpty ? 0.0 : allScores.reduce((a, b) => a > b ? a : b);

    final languagesStudied =
        allProgress.map((p) => p.language).toSet().toList();

    return {
      'totalAttempts': totalAttempts,
      'averageScore': averageScore,
      'bestScore': bestScore,
      'totalPhrases': allProgress.length,
      'languagesStudied': languagesStudied,
    };
  }

  Future<List<ToneAttempt>> getUnsyncedAttempts() async {
    await initialize();
    final allProgress = _progressBox.values;

    final unsyncedAttempts = <ToneAttempt>[];
    for (final progress in allProgress) {
      final unsynced = progress.attempts.where((a) => !a.syncedToServer);
      unsyncedAttempts.addAll(unsynced);
    }

    return unsyncedAttempts;
  }

  Future<void> markAttemptsSynced(List<ToneAttempt> attempts) async {
    await initialize();
    for (final attempt in attempts) {
      attempt.syncedToServer = true;
      await attempt.save();
    }
  }

  // Cleanup
  Future<void> clearCache() async {
    await initialize();
    await _cacheBox.clear();

    final dir = await getApplicationDocumentsDirectory();
    final cacheDir = Directory('${dir.path}/audio_cache');
    if (await cacheDir.exists()) {
      await cacheDir.delete(recursive: true);
    }
  }

  Future<void> deleteProgress(
      String userId, String phrase, String language) async {
    await initialize();
    final key = _generateKey(userId, phrase, language);
    await _progressBox.delete(key);
  }

  String _generateKey(String userId, String phrase, String language) {
    return '${userId}_${phrase}_$language';
  }
}
