/// Service for managing tone practice games
library;

import 'dart:math';
import '../models/tone_game_models.dart';

class ToneGameService {
  final Random _random = Random();

  // Mandarin minimal pairs database
  final Map<String, List<MinimalPair>> _mandarinMinimalPairs = {
    'flat_rising': [
      MinimalPair(
        word1: '妈',
        word2: '麻',
        tone1: 'flat',
        tone2: 'rising',
        meaning1: 'mother',
        meaning2: 'hemp/numb',
      ),
      MinimalPair(
        word1: '书',
        word2: '熟',
        tone1: 'flat',
        tone2: 'rising',
        meaning1: 'book',
        meaning2: 'ripe',
      ),
    ],
    'rising_dipping': [
      MinimalPair(
        word1: '麻',
        word2: '马',
        tone1: 'rising',
        tone2: 'dipping',
        meaning1: 'hemp',
        meaning2: 'horse',
      ),
      MinimalPair(
        word1: '来',
        word2: '老',
        tone1: 'rising',
        tone2: 'dipping',
        meaning1: 'come',
        meaning2: 'old',
      ),
    ],
    'dipping_falling': [
      MinimalPair(
        word1: '马',
        word2: '骂',
        tone1: 'dipping',
        tone2: 'falling',
        meaning1: 'horse',
        meaning2: 'scold',
      ),
      MinimalPair(
        word1: '好',
        word2: '号',
        tone1: 'dipping',
        tone2: 'falling',
        meaning1: 'good',
        meaning2: 'number',
      ),
    ],
  };

  // Tone sandhi rules database
  final List<ToneSandhiRule> _toneSandhiRules = [
    ToneSandhiRule(
      id: 'third_third',
      description: 'Two third tones: first becomes second tone',
      baseForm: '你好 (nǐ hǎo)',
      changedForm: '你好 (ní hǎo)',
      example: 'The first 你 changes from third to second tone',
      difficulty: DifficultyLevel.intermediate,
    ),
    ToneSandhiRule(
      id: 'yi_tone',
      description: 'Yi (一) tone changes based on following tone',
      baseForm: '一个 (yī gè) → 一天 (yī tiān)',
      changedForm: '一个 (yí gè) → 一天 (yì tiān)',
      example: 'Fourth tone before 4th, second tone before 1st/2nd/3rd',
      difficulty: DifficultyLevel.advanced,
    ),
    ToneSandhiRule(
      id: 'bu_tone',
      description: 'Bu (不) becomes second tone before fourth tone',
      baseForm: '不是 (bù shì)',
      changedForm: '不是 (bú shì)',
      example: 'Bu changes to second tone before fourth tone',
      difficulty: DifficultyLevel.intermediate,
    ),
  ];

  /// Generate tone matching challenges
  List<ToneChallenge> generateToneMatchingChallenges({
    required String language,
    required DifficultyLevel difficulty,
    int count = 10,
  }) {
    final challenges = <ToneChallenge>[];
    final tones = _getTonesForLanguage(language);

    for (int i = 0; i < count; i++) {
      final targetTone = tones[_random.nextInt(tones.length)];
      final word = _getWordForTone(language, targetTone);
      final options = _generateToneOptions(language, targetTone, difficulty);

      challenges.add(ToneChallenge(
        id: 'match_${language}_${i}',
        type: GameType.toneMatching,
        targetWord: word,
        targetTone: targetTone,
        options: options,
        correctAnswer: targetTone,
        difficulty: difficulty,
        hint: _getHintForTone(targetTone),
        points: _getPointsForDifficulty(difficulty),
      ));
    }

    return challenges;
  }

  /// Generate minimal pair challenges
  List<ToneChallenge> generateMinimalPairChallenges({
    required String language,
    required DifficultyLevel difficulty,
    int count = 10,
  }) {
    final challenges = <ToneChallenge>[];

    if (language == 'mandarin') {
      final allPairs = _mandarinMinimalPairs.values.expand((e) => e).toList();

      for (int i = 0; i < count && allPairs.isNotEmpty; i++) {
        final pair = allPairs[_random.nextInt(allPairs.length)];
        final useWord1 = _random.nextBool();

        challenges.add(ToneChallenge(
          id: 'pair_${language}_${i}',
          type: GameType.minimalPairs,
          targetWord: useWord1 ? pair.word1 : pair.word2,
          targetTone: useWord1 ? pair.tone1 : pair.tone2,
          options: [pair.word1, pair.word2],
          correctAnswer: useWord1 ? pair.word1 : pair.word2,
          difficulty: difficulty,
          hint: 'Meaning: ${useWord1 ? pair.meaning1 : pair.meaning2}',
          points: _getPointsForDifficulty(difficulty) + 5, // Bonus for pairs
        ));
      }
    }

    return challenges;
  }

  /// Generate tone sandhi puzzles
  List<ToneChallenge> generateToneSandhiChallenges({
    required DifficultyLevel difficulty,
    int count = 5,
  }) {
    final challenges = <ToneChallenge>[];
    final rules = _toneSandhiRules
        .where((r) =>
            difficulty == DifficultyLevel.beginner ||
            r.difficulty.index <= difficulty.index)
        .toList();

    for (int i = 0; i < count && rules.isNotEmpty; i++) {
      final rule = rules[_random.nextInt(rules.length)];

      challenges.add(ToneChallenge(
        id: 'sandhi_${i}',
        type: GameType.toneSandhi,
        targetWord: rule.baseForm,
        targetTone: rule.changedForm,
        options: [rule.baseForm, rule.changedForm],
        correctAnswer: rule.changedForm,
        difficulty: difficulty,
        hint: rule.description,
        points: _getPointsForDifficulty(difficulty) + 10, // Bonus for sandhi
      ));
    }

    return challenges;
  }

  /// Get challenges based on game type
  List<ToneChallenge> getChallenges({
    required GameType type,
    required String language,
    required DifficultyLevel difficulty,
    int count = 10,
  }) {
    switch (type) {
      case GameType.toneMatching:
        return generateToneMatchingChallenges(
          language: language,
          difficulty: difficulty,
          count: count,
        );
      case GameType.minimalPairs:
        return generateMinimalPairChallenges(
          language: language,
          difficulty: difficulty,
          count: count,
        );
      case GameType.toneSandhi:
        return generateToneSandhiChallenges(
          difficulty: difficulty,
          count: count,
        );
    }
  }

  /// Calculate score with bonuses
  int calculateScore({
    required bool isCorrect,
    required double confidence,
    required int timeSpentMs,
    required int basePoints,
    required int streak,
  }) {
    if (!isCorrect) return 0;

    int score = basePoints;

    // Confidence bonus (up to 50%)
    score += (basePoints * (confidence * 0.5)).round();

    // Speed bonus (under 3 seconds gets bonus)
    if (timeSpentMs < 3000) {
      score += ((3000 - timeSpentMs) / 100).round();
    }

    // Streak bonus
    if (streak >= 3) {
      score += (streak * 2);
    }

    return score;
  }

  /// Get next difficulty based on performance
  DifficultyLevel getNextDifficulty({
    required DifficultyLevel current,
    required double accuracy,
    required int gamesPlayed,
  }) {
    // Require good performance before advancing
    if (accuracy < 0.7 || gamesPlayed < 5) {
      return current;
    }

    // Advance if accuracy is high
    if (accuracy >= 0.9 && current != DifficultyLevel.expert) {
      return DifficultyLevel.values[current.index + 1];
    }

    return current;
  }

  // Helper methods
  List<String> _getTonesForLanguage(String language) {
    switch (language) {
      case 'mandarin':
        return ['flat', 'rising', 'dipping', 'falling', 'neutral'];
      case 'vietnamese':
        return ['level', 'rising', 'falling', 'question', 'tumbling', 'heavy'];
      case 'thai':
        return ['mid', 'low', 'falling', 'high', 'rising'];
      case 'cantonese':
        return [
          'high_level',
          'mid_rising',
          'mid_level',
          'low_falling',
          'low_rising',
          'low_level'
        ];
      default:
        return ['flat', 'rising', 'dipping', 'falling'];
    }
  }

  String _getWordForTone(String language, String tone) {
    // Database of example words for each tone
    final words = {
      'mandarin': {
        'flat': '妈 (mā)',
        'rising': '麻 (má)',
        'dipping': '马 (mǎ)',
        'falling': '骂 (mà)',
        'neutral': '吗 (ma)',
      },
      'vietnamese': {
        'level': 'ma',
        'rising': 'má',
        'falling': 'mà',
        'question': 'mả',
        'tumbling': 'mã',
        'heavy': 'mạ',
      },
    };

    return words[language]?[tone] ?? tone;
  }

  List<String> _generateToneOptions(
      String language, String correctTone, DifficultyLevel difficulty) {
    final allTones = _getTonesForLanguage(language);
    final options = <String>[correctTone];

    // Number of options based on difficulty
    final optionCount = difficulty == DifficultyLevel.beginner
        ? 3
        : difficulty == DifficultyLevel.intermediate
            ? 4
            : 5;

    // Add random wrong options
    final wrongTones = allTones.where((t) => t != correctTone).toList()
      ..shuffle();
    options.addAll(wrongTones.take(optionCount - 1));

    return options..shuffle();
  }

  String? _getHintForTone(String tone) {
    final hints = {
      'flat': 'High and steady, like singing a long note',
      'rising': 'Goes up, like asking a question',
      'dipping': 'Dips down then rises, like "really?"',
      'falling': 'Sharp drop, like a command',
      'neutral': 'Short and light, no tone',
    };

    return hints[tone];
  }

  int _getPointsForDifficulty(DifficultyLevel difficulty) {
    switch (difficulty) {
      case DifficultyLevel.beginner:
        return 10;
      case DifficultyLevel.intermediate:
        return 20;
      case DifficultyLevel.advanced:
        return 30;
      case DifficultyLevel.expert:
        return 50;
    }
  }
}
