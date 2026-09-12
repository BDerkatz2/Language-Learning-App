/// Models for native speaker audio library
library;

enum AudioQuality {
  low,
  medium,
  high,
  studio;

  int get bitrate {
    switch (this) {
      case AudioQuality.low:
        return 64;
      case AudioQuality.medium:
        return 128;
      case AudioQuality.high:
        return 192;
      case AudioQuality.studio:
        return 320;
    }
  }
}

enum SpeakerGender { male, female, other }

enum SpeakerAge {
  child,
  young,
  adult,
  senior;

  String get displayName {
    switch (this) {
      case SpeakerAge.child:
        return 'Child (5-12)';
      case SpeakerAge.young:
        return 'Young (13-30)';
      case SpeakerAge.adult:
        return 'Adult (31-60)';
      case SpeakerAge.senior:
        return 'Senior (60+)';
    }
  }
}

class NativeSpeaker {
  final String id;
  final String name;
  final String language;
  final String dialect;
  final SpeakerGender gender;
  final SpeakerAge age;
  final String? region;
  final String? avatarUrl;
  final String bio;
  final int recordingCount;
  final double rating;
  final bool isVerified;

  NativeSpeaker({
    required this.id,
    required this.name,
    required this.language,
    required this.dialect,
    required this.gender,
    required this.age,
    this.region,
    this.avatarUrl,
    required this.bio,
    this.recordingCount = 0,
    this.rating = 0.0,
    this.isVerified = false,
  });

  factory NativeSpeaker.fromJson(Map<String, dynamic> json) {
    return NativeSpeaker(
      id: json['id'],
      name: json['name'],
      language: json['language'],
      dialect: json['dialect'],
      gender: SpeakerGender.values.firstWhere(
        (e) => e.name == json['gender'],
        orElse: () => SpeakerGender.other,
      ),
      age: SpeakerAge.values.firstWhere(
        (e) => e.name == json['age'],
        orElse: () => SpeakerAge.adult,
      ),
      region: json['region'],
      avatarUrl: json['avatar_url'],
      bio: json['bio'],
      recordingCount: json['recording_count'] ?? 0,
      rating: (json['rating'] ?? 0.0).toDouble(),
      isVerified: json['is_verified'] ?? false,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'name': name,
      'language': language,
      'dialect': dialect,
      'gender': gender.name,
      'age': age.name,
      'region': region,
      'avatar_url': avatarUrl,
      'bio': bio,
      'recording_count': recordingCount,
      'rating': rating,
      'is_verified': isVerified,
    };
  }
}

class AudioRecording {
  final String id;
  final String speakerId;
  final String text;
  final String? translation;
  final String language;
  final String? tone;
  final List<String> tags;
  final String audioUrl;
  final AudioQuality quality;
  final int durationMs;
  final int sampleRate;
  final String format;
  final DateTime recordedAt;
  final int downloadCount;
  final double rating;
  final bool isPremium;
  final Map<String, dynamic>? metadata;

  AudioRecording({
    required this.id,
    required this.speakerId,
    required this.text,
    this.translation,
    required this.language,
    this.tone,
    this.tags = const [],
    required this.audioUrl,
    required this.quality,
    required this.durationMs,
    this.sampleRate = 44100,
    this.format = 'mp3',
    required this.recordedAt,
    this.downloadCount = 0,
    this.rating = 0.0,
    this.isPremium = false,
    this.metadata,
  });

  factory AudioRecording.fromJson(Map<String, dynamic> json) {
    return AudioRecording(
      id: json['id'],
      speakerId: json['speaker_id'],
      text: json['text'],
      translation: json['translation'],
      language: json['language'],
      tone: json['tone'],
      tags: List<String>.from(json['tags'] ?? []),
      audioUrl: json['audio_url'],
      quality: AudioQuality.values.firstWhere(
        (e) => e.name == json['quality'],
        orElse: () => AudioQuality.medium,
      ),
      durationMs: json['duration_ms'],
      sampleRate: json['sample_rate'] ?? 44100,
      format: json['format'] ?? 'mp3',
      recordedAt: DateTime.parse(json['recorded_at']),
      downloadCount: json['download_count'] ?? 0,
      rating: (json['rating'] ?? 0.0).toDouble(),
      isPremium: json['is_premium'] ?? false,
      metadata: json['metadata'],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'speaker_id': speakerId,
      'text': text,
      'translation': translation,
      'language': language,
      'tone': tone,
      'tags': tags,
      'audio_url': audioUrl,
      'quality': quality.name,
      'duration_ms': durationMs,
      'sample_rate': sampleRate,
      'format': format,
      'recorded_at': recordedAt.toIso8601String(),
      'download_count': downloadCount,
      'rating': rating,
      'is_premium': isPremium,
      'metadata': metadata,
    };
  }

  String get durationFormatted {
    final seconds = (durationMs / 1000).round();
    final minutes = seconds ~/ 60;
    final remainingSeconds = seconds % 60;
    return minutes > 0
        ? '$minutes:${remainingSeconds.toString().padLeft(2, '0')}'
        : '${seconds}s';
  }
}

class AudioCollection {
  final String id;
  final String name;
  final String description;
  final String language;
  final String category;
  final String? coverImageUrl;
  final List<String> recordingIds;
  final int recordingCount;
  final DateTime createdAt;
  final DateTime updatedAt;
  final bool isFeatured;

  AudioCollection({
    required this.id,
    required this.name,
    required this.description,
    required this.language,
    required this.category,
    this.coverImageUrl,
    this.recordingIds = const [],
    required this.recordingCount,
    required this.createdAt,
    required this.updatedAt,
    this.isFeatured = false,
  });

  factory AudioCollection.fromJson(Map<String, dynamic> json) {
    return AudioCollection(
      id: json['id'],
      name: json['name'],
      description: json['description'],
      language: json['language'],
      category: json['category'],
      coverImageUrl: json['cover_image_url'],
      recordingIds: List<String>.from(json['recording_ids'] ?? []),
      recordingCount: json['recording_count'] ?? 0,
      createdAt: DateTime.parse(json['created_at']),
      updatedAt: DateTime.parse(json['updated_at']),
      isFeatured: json['is_featured'] ?? false,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'name': name,
      'description': description,
      'language': language,
      'category': category,
      'cover_image_url': coverImageUrl,
      'recording_ids': recordingIds,
      'recording_count': recordingCount,
      'created_at': createdAt.toIso8601String(),
      'updated_at': updatedAt.toIso8601String(),
      'is_featured': isFeatured,
    };
  }
}

class AudioLibraryFilter {
  final String? language;
  final String? tone;
  final List<String>? tags;
  final SpeakerGender? gender;
  final SpeakerAge? age;
  final AudioQuality? minQuality;
  final bool? premiumOnly;
  final String? searchQuery;
  final int? limit;
  final int? offset;

  AudioLibraryFilter({
    this.language,
    this.tone,
    this.tags,
    this.gender,
    this.age,
    this.minQuality,
    this.premiumOnly,
    this.searchQuery,
    this.limit = 20,
    this.offset = 0,
  });

  Map<String, dynamic> toQueryParams() {
    final params = <String, dynamic>{};

    if (language != null) params['language'] = language;
    if (tone != null) params['tone'] = tone;
    if (tags != null && tags!.isNotEmpty) params['tags'] = tags!.join(',');
    if (gender != null) params['gender'] = gender!.name;
    if (age != null) params['age'] = age!.name;
    if (minQuality != null) params['min_quality'] = minQuality!.name;
    if (premiumOnly != null) params['premium_only'] = premiumOnly;
    if (searchQuery != null && searchQuery!.isNotEmpty) {
      params['search'] = searchQuery;
    }
    if (limit != null) params['limit'] = limit;
    if (offset != null) params['offset'] = offset;

    return params;
  }
}

class CachedAudio {
  final String recordingId;
  final String localPath;
  final int sizeBytes;
  final DateTime cachedAt;
  final DateTime lastAccessedAt;
  final int accessCount;

  CachedAudio({
    required this.recordingId,
    required this.localPath,
    required this.sizeBytes,
    required this.cachedAt,
    required this.lastAccessedAt,
    this.accessCount = 0,
  });

  factory CachedAudio.fromJson(Map<String, dynamic> json) {
    return CachedAudio(
      recordingId: json['recording_id'],
      localPath: json['local_path'],
      sizeBytes: json['size_bytes'],
      cachedAt: DateTime.parse(json['cached_at']),
      lastAccessedAt: DateTime.parse(json['last_accessed_at']),
      accessCount: json['access_count'] ?? 0,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'recording_id': recordingId,
      'local_path': localPath,
      'size_bytes': sizeBytes,
      'cached_at': cachedAt.toIso8601String(),
      'last_accessed_at': lastAccessedAt.toIso8601String(),
      'access_count': accessCount,
    };
  }

  CachedAudio copyWith({
    DateTime? lastAccessedAt,
    int? accessCount,
  }) {
    return CachedAudio(
      recordingId: recordingId,
      localPath: localPath,
      sizeBytes: sizeBytes,
      cachedAt: cachedAt,
      lastAccessedAt: lastAccessedAt ?? this.lastAccessedAt,
      accessCount: accessCount ?? this.accessCount,
    );
  }
}
