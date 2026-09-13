/// Service for managing native speaker audio library
library;

import 'dart:io';
import 'dart:convert';
import 'package:dio/dio.dart';
import 'package:path_provider/path_provider.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:just_audio/just_audio.dart';
import '../models/native_speaker_audio.dart';
import '../../../core/network/api_endpoints.dart';

class NativeSpeakerLibraryService {
  final Dio _dio;
  final String baseUrl;
  final AudioPlayer _audioPlayer = AudioPlayer();

  static const String _cacheKey = 'cached_audio_library';
  static const int _maxCacheSizeBytes = 500 * 1024 * 1024; // 500 MB
  static const int _maxCacheAgeHours = 168; // 7 days
  static const int _cacheCleanupThreshold =
      400 * 1024 * 1024; // 400 MB - trigger cleanup

  Map<String, CachedAudio> _cache = {};
  bool _isInitialized = false;

  NativeSpeakerLibraryService({
    required this.baseUrl,
    Dio? dio,
  }) : _dio = dio ?? Dio();

  /// Initialize service and load cache
  Future<void> initialize() async {
    if (_isInitialized) return;

    await _loadCache();
    _isInitialized = true;
  }

  /// Get all speakers
  Future<List<NativeSpeaker>> getSpeakers({
    String? language,
    int limit = 20,
  }) async {
    try {
      final params = <String, dynamic>{};
      if (language != null) params['language'] = language;
      params['limit'] = limit;

      final response = await _dio.get(
        '$baseUrl${ApiEndpoints.audioSpeakers}',
        queryParameters: params,
      );

      return (response.data['speakers'] as List)
          .map((json) => NativeSpeaker.fromJson(json))
          .toList();
    } catch (e) {
      throw AudioLibraryException('Failed to fetch speakers: $e');
    }
  }

  /// Get speaker by ID
  Future<NativeSpeaker> getSpeaker(int speakerId) async {
    try {
      final response = await _dio.get(
        '$baseUrl${ApiEndpoints.audioSpeaker(speakerId)}',
      );

      return NativeSpeaker.fromJson(response.data);
    } catch (e) {
      throw AudioLibraryException('Failed to fetch speaker: $e');
    }
  }

  /// Search recordings with filters
  Future<List<AudioRecording>> searchRecordings({
    AudioLibraryFilter? filter,
  }) async {
    try {
      final response = await _dio.get(
        '$baseUrl${ApiEndpoints.audioRecordings}',
        queryParameters: filter?.toQueryParams() ?? {},
      );

      return (response.data['recordings'] as List)
          .map((json) => AudioRecording.fromJson(json))
          .toList();
    } catch (e) {
      throw AudioLibraryException('Failed to search recordings: $e');
    }
  }

  /// Get recording by ID
  Future<AudioRecording> getRecording(int recordingId) async {
    try {
      final response = await _dio.get(
        '$baseUrl${ApiEndpoints.audioRecording(recordingId)}',
      );

      return AudioRecording.fromJson(response.data);
    } catch (e) {
      throw AudioLibraryException('Failed to fetch recording: $e');
    }
  }

  /// Get recordings by speaker
  Future<List<AudioRecording>> getRecordingsBySpeaker(
    int speakerId, {
    int limit = 50,
  }) async {
    try {
      final response = await _dio.get(
        '$baseUrl${ApiEndpoints.audioSpeakerRecordings(speakerId)}',
        queryParameters: {'limit': limit},
      );

      return (response.data['recordings'] as List)
          .map((json) => AudioRecording.fromJson(json))
          .toList();
    } catch (e) {
      throw AudioLibraryException('Failed to fetch speaker recordings: $e');
    }
  }

  /// Get featured collections
  Future<List<AudioCollection>> getFeaturedCollections({
    String? language,
  }) async {
    try {
      final params = <String, dynamic>{'featured': true};
      if (language != null) params['language'] = language;

      final response = await _dio.get(
        '$baseUrl${ApiEndpoints.audioCollections}',
        queryParameters: params,
      );

      return (response.data['collections'] as List)
          .map((json) => AudioCollection.fromJson(json))
          .toList();
    } catch (e) {
      throw AudioLibraryException('Failed to fetch collections: $e');
    }
  }

  /// Get collection recordings
  Future<List<AudioRecording>> getCollectionRecordings(
    int collectionId,
  ) async {
    try {
      final response = await _dio.get(
        '$baseUrl${ApiEndpoints.audioCollectionRecordings(collectionId)}',
      );

      return (response.data['recordings'] as List)
          .map((json) => AudioRecording.fromJson(json))
          .toList();
    } catch (e) {
      throw AudioLibraryException('Failed to fetch collection recordings: $e');
    }
  }

  /// Play audio recording
  Future<void> playRecording(AudioRecording recording) async {
    try {
      // Check if cached
      final cachedPath = await _getCachedPath(recording.id);

      if (cachedPath != null && await File(cachedPath).exists()) {
        await _audioPlayer.setFilePath(cachedPath);
        await _updateCacheAccess(recording.id);
      } else {
        // Stream from URL
        await _audioPlayer.setUrl(recording.audioUrl);

        // Cache in background
        _cacheRecording(recording);
      }

      await _audioPlayer.play();
    } catch (e) {
      throw AudioLibraryException('Failed to play recording: $e');
    }
  }

  /// Pause playback
  Future<void> pause() async {
    await _audioPlayer.pause();
  }

  /// Stop playback
  Future<void> stop() async {
    await _audioPlayer.stop();
  }

  /// Get current playback position
  Stream<Duration> get positionStream => _audioPlayer.positionStream;

  /// Get playback state
  Stream<PlayerState> get playerStateStream => _audioPlayer.playerStateStream;

  /// Download and cache recording
  Future<String> downloadRecording(
    AudioRecording recording, {
    Function(int, int)? onProgress,
  }) async {
    try {
      final cachedPath = await _getCachedPath(recording.id);
      if (cachedPath != null && await File(cachedPath).exists()) {
        return cachedPath;
      }

      final cacheDir = await _getCacheDirectory();
      final filePath = '${cacheDir.path}/${recording.id}.${recording.format}';

      await _dio.download(
        recording.audioUrl,
        filePath,
        onReceiveProgress: onProgress,
      );

      final file = File(filePath);
      final sizeBytes = await file.length();

      await _addToCache(CachedAudio(
        recordingId: recording.id,
        localPath: filePath,
        sizeBytes: sizeBytes,
        cachedAt: DateTime.now(),
        lastAccessedAt: DateTime.now(),
        accessCount: 1,
      ));

      return filePath;
    } catch (e) {
      throw AudioLibraryException('Failed to download recording: $e');
    }
  }

  /// Check if recording is cached
  Future<bool> isCached(String recordingId) async {
    final path = await _getCachedPath(recordingId);
    if (path == null) return false;
    return await File(path).exists();
  }

  /// Get cache size in bytes
  Future<int> getCacheSize() async {
    return _cache.values.fold<int>(0, (sum, cached) => sum + cached.sizeBytes);
  }

  /// Clear all cache
  Future<void> clearCache() async {
    for (final cached in _cache.values) {
      final file = File(cached.localPath);
      if (await file.exists()) {
        await file.delete();
      }
    }

    _cache.clear();
    await _saveCache();
  }

  /// Remove specific recording from cache
  Future<void> removeCached(String recordingId) async {
    final cached = _cache[recordingId];
    if (cached != null) {
      final file = File(cached.localPath);
      if (await file.exists()) {
        await file.delete();
      }
      _cache.remove(recordingId);
      await _saveCache();
    }
  }

  /// Clean old cache entries if size exceeds limit
  Future<void> _cleanCache() async {
    final currentSize = await getCacheSize();
    final now = DateTime.now();

    // If cache is too large, clean expired entries
    if (currentSize > 50 * 1024 * 1024) {
      // Save cache to compact it
      await _saveCache();
    }

    // Clean expired entries first
    final expiredIds = <String>[];
    for (final entry in _cache.entries) {
      final age = now.difference(entry.value.cachedAt).inHours;
      if (age > _maxCacheAgeHours) {
        expiredIds.add(entry.key);
      }
    }

    for (final id in expiredIds) {
      await removeCached(id);
    }

    // Check if we need size-based cleanup
    final sizeAfterExpiry = await getCacheSize();
    if (sizeAfterExpiry > _cacheCleanupThreshold) {
      // Sort by access pattern: prefer frequently accessed recent files
      final sorted = _cache.values.toList()
        ..sort((a, b) {
          final scoreA =
              a.accessCount / (now.difference(a.lastAccessedAt).inHours + 1);
          final scoreB =
              b.accessCount / (now.difference(b.lastAccessedAt).inHours + 1);
          return scoreA.compareTo(scoreB); // Lower score = remove first
        });

      int freedSpace = 0;
      for (final cached in sorted) {
        await removeCached(cached.recordingId);
        freedSpace += cached.sizeBytes;

        if (sizeAfterExpiry - freedSpace < _maxCacheSizeBytes * 0.7) {
          break; // Stop when under 70% of max
        }
      }
    }
  }

  // Private methods

  Future<Directory> _getCacheDirectory() async {
    final appDir = await getApplicationDocumentsDirectory();
    final cacheDir = Directory('${appDir.path}/audio_cache');

    if (!await cacheDir.exists()) {
      await cacheDir.create(recursive: true);
    }

    return cacheDir;
  }

  Future<String?> _getCachedPath(String recordingId) async {
    return _cache[recordingId]?.localPath;
  }

  Future<void> _cacheRecording(AudioRecording recording) async {
    try {
      await downloadRecording(recording);
      await _cleanCache();
    } catch (e) {
      // Silent fail - caching is optional
      print('Cache error: $e');
    }
  }

  Future<void> _addToCache(CachedAudio cached) async {
    _cache[cached.recordingId] = cached;
    await _saveCache();
  }

  Future<void> _updateCacheAccess(String recordingId) async {
    final cached = _cache[recordingId];
    if (cached != null) {
      _cache[recordingId] = cached.copyWith(
        lastAccessedAt: DateTime.now(),
        accessCount: cached.accessCount + 1,
      );
      await _saveCache();
    }
  }

  Future<void> _loadCache() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final cacheJson = prefs.getString(_cacheKey);

      if (cacheJson != null) {
        final cacheData = jsonDecode(cacheJson) as Map<String, dynamic>;
        _cache = cacheData.map(
          (key, value) => MapEntry(key, CachedAudio.fromJson(value)),
        );
      }
    } catch (e) {
      print('Failed to load cache: $e');
      _cache = {};
    }
  }

  Future<void> _saveCache() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final cacheData = _cache.map(
        (key, value) => MapEntry(key, value.toJson()),
      );
      await prefs.setString(_cacheKey, jsonEncode(cacheData));
    } catch (e) {
      print('Failed to save cache: $e');
    }
  }

  void dispose() {
    _audioPlayer.dispose();
    _dio.close();
  }
}

class AudioLibraryException implements Exception {
  final String message;
  AudioLibraryException(this.message);

  @override
  String toString() => 'AudioLibraryException: $message';
}
