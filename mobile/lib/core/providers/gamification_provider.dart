import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../models/gamification_model.dart';
import '../services/gamification_service.dart';

// Gamification stats provider
final gamificationStatsProvider =
    FutureProvider<GamificationStats>((ref) async {
  final service = ref.read(gamificationServiceProvider);
  return await service.getStats();
});

// Achievements provider
final achievementsProvider = FutureProvider<List<Achievement>>((ref) async {
  final service = ref.read(gamificationServiceProvider);
  return await service.getAchievements();
});

// Unlocked achievements provider
final unlockedAchievementsProvider =
    FutureProvider<List<Achievement>>((ref) async {
  final service = ref.read(gamificationServiceProvider);
  return await service.getAchievements(unlockedOnly: true);
});

// Streak provider
final streakProvider = FutureProvider<StreakInfo>((ref) async {
  final service = ref.read(gamificationServiceProvider);
  return await service.getStreak();
});

// Leaderboard provider
final leaderboardProvider =
    FutureProvider.family<List<LeaderboardEntry>, LeaderboardParams>(
        (ref, params) async {
  final service = ref.read(gamificationServiceProvider);
  return await service.getLeaderboard(
    scope: params.scope,
    timeframe: params.timeframe,
    limit: params.limit,
  );
});

class LeaderboardParams {
  final String scope;
  final String timeframe;
  final int limit;

  LeaderboardParams({
    this.scope = 'global',
    this.timeframe = 'weekly',
    this.limit = 50,
  });

  @override
  bool operator ==(Object other) =>
      identical(this, other) ||
      other is LeaderboardParams &&
          runtimeType == other.runtimeType &&
          scope == other.scope &&
          timeframe == other.timeframe &&
          limit == other.limit;

  @override
  int get hashCode => scope.hashCode ^ timeframe.hashCode ^ limit.hashCode;
}

// XP state notifier
class XpState {
  final bool isAwarding;
  final XpAwardResult? lastAward;
  final String? error;

  XpState({
    this.isAwarding = false,
    this.lastAward,
    this.error,
  });

  XpState copyWith({
    bool? isAwarding,
    XpAwardResult? lastAward,
    String? error,
  }) {
    return XpState(
      isAwarding: isAwarding ?? this.isAwarding,
      lastAward: lastAward ?? this.lastAward,
      error: error,
    );
  }
}

final xpStateProvider = StateNotifierProvider<XpNotifier, XpState>((ref) {
  return XpNotifier(ref.read(gamificationServiceProvider));
});

class XpNotifier extends StateNotifier<XpState> {
  final GamificationService _service;

  XpNotifier(this._service) : super(XpState());

  Future<void> awardXp({
    required String activity,
    Map<String, dynamic>? metadata,
  }) async {
    state = state.copyWith(isAwarding: true, error: null);

    try {
      final result = await _service.awardXp(
        activity: activity,
        metadata: metadata,
      );

      state = state.copyWith(
        isAwarding: false,
        lastAward: result,
      );

      // Refresh stats after awarding XP
      // This will trigger a rebuild of any widgets watching gamificationStatsProvider
    } catch (e) {
      state = state.copyWith(
        isAwarding: false,
        error: e.toString(),
      );
    }
  }

  Future<void> recordDailyLogin() async {
    state = state.copyWith(isAwarding: true, error: null);

    try {
      final result = await _service.recordDailyLogin();

      state = state.copyWith(
        isAwarding: false,
        lastAward: result,
      );
    } catch (e) {
      state = state.copyWith(
        isAwarding: false,
        error: e.toString(),
      );
    }
  }
}
