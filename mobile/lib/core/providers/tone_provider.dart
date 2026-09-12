import 'dart:io';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../models/tone_model.dart';
import '../services/tone_service.dart';

// Supported languages provider
final supportedToneLanguagesProvider =
    FutureProvider<Map<String, dynamic>>((ref) async {
  final toneService = ref.read(toneServiceProvider);
  return await toneService.getSupportedLanguages();
});

// Tone system info provider
final toneSystemInfoProvider =
    FutureProvider.family<ToneSystemInfo, String>((ref, languageCode) async {
  final toneService = ref.read(toneServiceProvider);
  return await toneService.getToneSystemInfo(languageCode);
});

// Languages with sandhi provider
final languagesWithSandhiProvider =
    FutureProvider<List<Map<String, dynamic>>>((ref) async {
  final toneService = ref.read(toneServiceProvider);
  return await toneService.getLanguagesWithSandhi();
});

// Tone detection state
class ToneDetectionState {
  final bool isAnalyzing;
  final ToneDetectionResult? result;
  final String? error;

  ToneDetectionState({
    this.isAnalyzing = false,
    this.result,
    this.error,
  });

  ToneDetectionState copyWith({
    bool? isAnalyzing,
    ToneDetectionResult? result,
    String? error,
  }) {
    return ToneDetectionState(
      isAnalyzing: isAnalyzing ?? this.isAnalyzing,
      result: result ?? this.result,
      error: error,
    );
  }
}

// Tone detection state provider
final toneDetectionStateProvider =
    StateNotifierProvider<ToneDetectionNotifier, ToneDetectionState>((ref) {
  return ToneDetectionNotifier(ref.read(toneServiceProvider));
});

class ToneDetectionNotifier extends StateNotifier<ToneDetectionState> {
  final ToneService _toneService;

  ToneDetectionNotifier(this._toneService) : super(ToneDetectionState());

  Future<void> analyzeAudio({
    required String audioPath,
    required String language,
    required String referenceText,
    String? expectedTones,
  }) async {
    state = state.copyWith(isAnalyzing: true, error: null);

    try {
      final result = await _toneService.detectTones(
        audioFile: File(audioPath),
        language: language,
        referenceText: referenceText,
        expectedTones: expectedTones,
      );

      state = state.copyWith(
        isAnalyzing: false,
        result: result,
      );
    } catch (e) {
      state = state.copyWith(
        isAnalyzing: false,
        error: e.toString(),
      );
    }
  }

  void clearResult() {
    state = ToneDetectionState();
  }
}
