import 'dart:io';
import 'package:flutter/foundation.dart';
import 'package:path_provider/path_provider.dart';
import 'dart:math' as math;

/// Service for optimizing audio recordings
class AudioOptimizationService {
  // Audio quality thresholds
  static const double minAcceptableVolume = -60.0; // dB
  static const double maxAcceptableVolume = -3.0; // dB
  static const int minDurationMs = 100;
  static const int maxSilenceDurationMs = 2000;

  /// Analyze audio quality
  Future<AudioQualityReport> analyzeAudioQuality(Uint8List audioData) async {
    try {
      final samples = _bytesToSamples(audioData);

      final volume = _calculateRMSVolume(samples);
      final snr = _estimateSignalToNoiseRatio(samples);
      final clipping = _detectClipping(samples);
      final silenceRatio = _calculateSilenceRatio(samples);
      final dynamicRange = _calculateDynamicRange(samples);

      final issues = <String>[];
      final warnings = <String>[];

      // Check for issues
      if (volume < minAcceptableVolume) {
        issues.add('Volume too low - please speak louder');
      } else if (volume < -40.0) {
        warnings.add('Volume is low - consider speaking louder');
      }

      if (volume > maxAcceptableVolume) {
        issues.add('Volume too high - risk of distortion');
      }

      if (clipping > 0.01) {
        issues.add('Audio clipping detected - reduce input gain');
      } else if (clipping > 0.001) {
        warnings.add('Minor clipping detected');
      }

      if (snr < 10.0) {
        issues.add('High background noise - find a quieter location');
      } else if (snr < 20.0) {
        warnings.add('Background noise detected');
      }

      if (silenceRatio > 0.7) {
        warnings.add('Long silence periods detected');
      }

      if (dynamicRange < 10.0) {
        warnings.add('Low dynamic range - audio may be compressed');
      }

      final quality = _calculateOverallQuality((
        volume: volume,
        snr: snr,
        clipping: clipping,
        silenceRatio: silenceRatio,
        dynamicRange: dynamicRange,
      ));

      return AudioQualityReport(
        volumeDb: volume,
        signalToNoiseRatio: snr,
        clippingRatio: clipping,
        silenceRatio: silenceRatio,
        dynamicRange: dynamicRange,
        overallQuality: quality,
        issues: issues,
        warnings: warnings,
        isAcceptable: issues.isEmpty,
      );
    } catch (e) {
      debugPrint('Error analyzing audio quality: $e');
      return AudioQualityReport(
        volumeDb: 0,
        signalToNoiseRatio: 0,
        clippingRatio: 0,
        silenceRatio: 0,
        dynamicRange: 0,
        overallQuality: 0,
        issues: ['Analysis failed: $e'],
        warnings: [],
        isAcceptable: false,
      );
    }
  }

  /// Apply noise reduction
  Future<Uint8List> applyNoiseReduction(
    Uint8List audioData, {
    double noiseSensitivity = 0.5,
  }) async {
    try {
      final samples = _bytesToSamples(audioData);

      // Estimate noise floor
      final noiseFloor = _estimateNoiseFloor(samples);
      final threshold = noiseFloor * (1.0 + noiseSensitivity);

      // Apply spectral gating (simplified)
      final processedSamples = samples.map((sample) {
        final magnitude = sample.abs();
        if (magnitude < threshold) {
          // Attenuate noise
          return sample * (magnitude / threshold) * 0.3;
        }
        return sample;
      }).toList();

      return _samplesToBytes(processedSamples);
    } catch (e) {
      debugPrint('Error applying noise reduction: $e');
      return audioData;
    }
  }

  /// Apply automatic gain control
  Future<Uint8List> applyAutomaticGainControl(
    Uint8List audioData, {
    double targetDb = -20.0,
    double maxGainDb = 20.0,
  }) async {
    try {
      final samples = _bytesToSamples(audioData);

      // Calculate current RMS level
      final currentDb = _calculateRMSVolume(samples);
      final requiredGainDb = targetDb - currentDb;

      // Limit gain to prevent excessive amplification
      final actualGainDb = requiredGainDb.clamp(-maxGainDb, maxGainDb);
      final gainLinear = math.pow(10, actualGainDb / 20.0).toDouble();

      // Apply gain with soft limiting
      final processedSamples = samples.map((sample) {
        final amplified = sample * gainLinear;
        // Soft clipper to prevent harsh distortion
        return _softClip(amplified);
      }).toList();

      return _samplesToBytes(processedSamples);
    } catch (e) {
      debugPrint('Error applying AGC: $e');
      return audioData;
    }
  }

  /// Optimize audio format (compress without quality loss)
  Future<File> optimizeAudioFile(
    File inputFile, {
    int targetBitrate = 48000,
    bool removesilence = true,
  }) async {
    try {
      final audioData = await inputFile.readAsBytes();
      var processedData = audioData;

      // Remove silence if requested
      if (removesilence) {
        processedData = await removeSilence(processedData);
      }

      // Apply basic compression
      processedData = await _compressAudio(processedData, targetBitrate);

      // Save optimized file
      final dir = await getTemporaryDirectory();
      final optimizedFile = File(
        '${dir.path}/optimized_${DateTime.now().millisecondsSinceEpoch}.wav',
      );
      await optimizedFile.writeAsBytes(processedData);

      return optimizedFile;
    } catch (e) {
      debugPrint('Error optimizing audio file: $e');
      return inputFile;
    }
  }

  /// Remove silence from audio
  Future<Uint8List> removeSilence(
    Uint8List audioData, {
    double silenceThresholdDb = -40.0,
    int minSilenceDurationMs = 500,
  }) async {
    try {
      final samples = _bytesToSamples(audioData);
      const sampleRate = 16000; // Assume 16kHz
      final minSilenceSamples = (minSilenceDurationMs * sampleRate) ~/ 1000;

      final silenceThresholdLinear = math.pow(10, silenceThresholdDb / 20.0);

      final keptSamples = <double>[];
      var silenceCount = 0;

      for (final sample in samples) {
        final magnitude = sample.abs();

        if (magnitude < silenceThresholdLinear) {
          silenceCount++;
          // Keep some silence for natural sound
          if (silenceCount < minSilenceSamples) {
            keptSamples.add(sample);
          }
        } else {
          silenceCount = 0;
          keptSamples.add(sample);
        }
      }

      return _samplesToBytes(keptSamples);
    } catch (e) {
      debugPrint('Error removing silence: $e');
      return audioData;
    }
  }

  /// Process audio in background
  Future<Uint8List> processInBackground(
    Uint8List audioData, {
    bool noiseReduction = true,
    bool autoGain = true,
    bool removeSilence = true,
  }) async {
    return compute(_processAudioIsolate, {
      'audioData': audioData,
      'noiseReduction': noiseReduction,
      'autoGain': autoGain,
      'removeSilence': removeSilence,
    });
  }

  // Private helper methods

  List<double> _bytesToSamples(Uint8List bytes) {
    final samples = <double>[];
    for (var i = 0; i < bytes.length - 1; i += 2) {
      final int16 = bytes[i] | (bytes[i + 1] << 8);
      final sample = int16.toSigned(16) / 32768.0;
      samples.add(sample);
    }
    return samples;
  }

  Uint8List _samplesToBytes(List<double> samples) {
    final bytes = <int>[];
    for (final sample in samples) {
      final clamped = sample.clamp(-1.0, 1.0);
      final int16 = (clamped * 32767).round();
      bytes.add(int16 & 0xFF);
      bytes.add((int16 >> 8) & 0xFF);
    }
    return Uint8List.fromList(bytes);
  }

  double _calculateRMSVolume(List<double> samples) {
    if (samples.isEmpty) return -120.0;

    final sumSquares = samples.fold<double>(
      0.0,
      (sum, sample) => sum + (sample * sample),
    );
    final rms = math.sqrt(sumSquares / samples.length);
    return 20 * math.log(rms + 1e-10) / math.ln10;
  }

  double _estimateSignalToNoiseRatio(List<double> samples) {
    if (samples.isEmpty) return 0.0;

    // Use first 10% as noise estimate
    final noiseLength = samples.length ~/ 10;
    final noiseSamples = samples.sublist(0, noiseLength);
    final signalSamples = samples.sublist(noiseLength);

    final noiseRms = _calculateRMS(noiseSamples);
    final signalRms = _calculateRMS(signalSamples);

    if (noiseRms == 0) return 100.0;
    return 20 * math.log(signalRms / noiseRms) / math.ln10;
  }

  double _calculateRMS(List<double> samples) {
    if (samples.isEmpty) return 0.0;
    final sumSquares = samples.fold<double>(
      0.0,
      (sum, sample) => sum + (sample * sample),
    );
    return math.sqrt(sumSquares / samples.length);
  }

  double _detectClipping(List<double> samples) {
    if (samples.isEmpty) return 0.0;

    const clipThreshold = 0.99;
    var clippedCount = 0;

    for (final sample in samples) {
      if (sample.abs() >= clipThreshold) {
        clippedCount++;
      }
    }

    return clippedCount / samples.length;
  }

  double _calculateSilenceRatio(List<double> samples) {
    if (samples.isEmpty) return 1.0;

    const silenceThreshold = 0.01;
    var silentCount = 0;

    for (final sample in samples) {
      if (sample.abs() < silenceThreshold) {
        silentCount++;
      }
    }

    return silentCount / samples.length;
  }

  double _calculateDynamicRange(List<double> samples) {
    if (samples.isEmpty) return 0.0;

    final magnitudes = samples.map((s) => s.abs()).toList()..sort();

    // Compare 95th percentile to 5th percentile
    final p95 = magnitudes[(magnitudes.length * 0.95).floor()];
    final p05 = magnitudes[(magnitudes.length * 0.05).floor()];

    if (p05 == 0) return 100.0;
    return 20 * math.log(p95 / p05) / math.ln10;
  }

  double _estimateNoiseFloor(List<double> samples) {
    if (samples.isEmpty) return 0.0;

    // Use minimum RMS of windowed segments
    const windowSize = 1024;
    var minRms = double.infinity;

    for (var i = 0; i < samples.length - windowSize; i += windowSize) {
      final window = samples.sublist(i, i + windowSize);
      final rms = _calculateRMS(window);
      if (rms < minRms) minRms = rms;
    }

    return minRms;
  }

  double _softClip(double sample) {
    // Hyperbolic tangent soft clipper
    final x = sample * 1.5;
    final ex = math.exp(x);
    final emx = math.exp(-x);
    final tanh = (ex - emx) / (ex + emx);

    final norm = 1.5;
    final en = math.exp(norm);
    final emn = math.exp(-norm);
    final tanhNorm = (en - emn) / (en + emn);

    return tanh / tanhNorm;
  }

  double _calculateOverallQuality(
      ({
        double volume,
        double snr,
        double clipping,
        double silenceRatio,
        double dynamicRange,
      }) params) {
    var score = 100.0;

    // Volume penalty
    if (params.volume < -40.0) {
      score -= ((-40.0 - params.volume) * 0.5).clamp(0, 30);
    }
    if (params.volume > -10.0) {
      score -= ((params.volume + 10.0) * 2).clamp(0, 20);
    }

    // SNR penalty
    if (params.snr < 30.0) {
      score -= ((30.0 - params.snr) * 1.5).clamp(0, 30);
    }

    // Clipping penalty
    score -= (params.clipping * 1000).clamp(0, 40);

    // Silence penalty
    if (params.silenceRatio > 0.5) {
      score -= ((params.silenceRatio - 0.5) * 40).clamp(0, 20);
    }

    // Dynamic range bonus
    if (params.dynamicRange < 20.0) {
      score -= ((20.0 - params.dynamicRange) * 0.5).clamp(0, 10);
    }

    return score.clamp(0, 100);
  }

  Future<Uint8List> _compressAudio(Uint8List data, int targetBitrate) async {
    // Simplified compression - in production, use actual codec
    return data;
  }
}

/// Isolate function for background processing
Future<Uint8List> _processAudioIsolate(Map<String, dynamic> params) async {
  final service = AudioOptimizationService();
  var audioData = params['audioData'] as Uint8List;

  if (params['noiseReduction'] == true) {
    audioData = await service.applyNoiseReduction(audioData);
  }

  if (params['autoGain'] == true) {
    audioData = await service.applyAutomaticGainControl(audioData);
  }

  if (params['removeSilence'] == true) {
    audioData = await service.removeSilence(audioData);
  }

  return audioData;
}

/// Audio quality report
class AudioQualityReport {
  final double volumeDb;
  final double signalToNoiseRatio;
  final double clippingRatio;
  final double silenceRatio;
  final double dynamicRange;
  final double overallQuality;
  final List<String> issues;
  final List<String> warnings;
  final bool isAcceptable;

  AudioQualityReport({
    required this.volumeDb,
    required this.signalToNoiseRatio,
    required this.clippingRatio,
    required this.silenceRatio,
    required this.dynamicRange,
    required this.overallQuality,
    required this.issues,
    required this.warnings,
    required this.isAcceptable,
  });

  String getQualityLevel() {
    if (overallQuality >= 90) return 'Excellent';
    if (overallQuality >= 75) return 'Good';
    if (overallQuality >= 60) return 'Fair';
    if (overallQuality >= 40) return 'Poor';
    return 'Very Poor';
  }

  Map<String, dynamic> toJson() => {
        'volumeDb': volumeDb,
        'signalToNoiseRatio': signalToNoiseRatio,
        'clippingRatio': clippingRatio,
        'silenceRatio': silenceRatio,
        'dynamicRange': dynamicRange,
        'overallQuality': overallQuality,
        'qualityLevel': getQualityLevel(),
        'issues': issues,
        'warnings': warnings,
        'isAcceptable': isAcceptable,
      };
}
