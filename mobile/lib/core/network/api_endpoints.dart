import '../config/app_config.dart';

class ApiEndpoints {
  // Base URL
  static String get baseUrl => AppConfig.apiBaseUrl;

  // Authentication
  static const String login = '/auth/login';
  static const String register = '/auth/register';
  static const String logout = '/auth/logout';
  static const String refreshToken = '/auth/refresh';
  static const String me = '/auth/me';

  // User
  static const String userProfile = '/users/profile';
  static const String updateProfile = '/users/profile';

  // Tone Detection
  static const String toneDetect = '/tone/detect';
  static const String toneSupportedLanguages = '/tone/supported-languages';
  static String toneSystemInfo(String language) =>
      '/tone/system-info/$language';
  static const String toneCompareNative = '/tone/compare-native';
  static const String toneLanguagesWithSandhi = '/tone/languages-with-sandhi';

  // Speech Recognition
  static const String speechAnalyze = '/speech/analyze';
  static const String speechPronunciation = '/speech/pronunciation';
  static const String speechCompare = '/speech/compare';

  // Writing Practice
  static const String writingAnalyze = '/writing/analyze';
  static const String writingSuggestions = '/writing/suggestions';
  static const String writingCompareTranslation =
      '/writing/compare-translation';
  static const String writingHistory = '/writing/history';
  static const String writingStats = '/writing/stats';

  // Learning Plans
  static const String learningPlans = '/learning-plans';
  static const String generatePlan = '/learning-plans/generate';
  static String learningPlanById(String id) => '/learning-plans/$id';
  static String learningPlanProgress(String id) =>
      '/learning-plans/$id/progress';
  static String learningPlanNextLesson(String id) =>
      '/learning-plans/$id/next-lesson';
  static String learningPlanAdjustDifficulty(String id) =>
      '/learning-plans/$id/adjust-difficulty';
  static const String learningPlanProgressOverview =
      '/learning-plans/progress/overview';

  // Gamification
  static const String gamificationAwardXp = '/gamification/xp/award';
  static const String gamificationStats = '/gamification/stats';
  static const String gamificationAchievements = '/gamification/achievements';
  static const String gamificationStreak = '/gamification/streak';
  static const String gamificationLeaderboard = '/gamification/leaderboard';
  static const String gamificationLevelInfo = '/gamification/level-info';
  static const String gamificationDailyLogin = '/gamification/daily-login';

  // Content Generation
  static const String contentGenerateLesson = '/content/generate-lesson';
  static String contentLesson(String id) => '/content/lesson/$id';
  static const String contentLessonsSearch = '/content/lessons/search';
  static const String contentGenerateVocabulary =
      '/content/vocabulary/generate';
  static const String contentGenerateExercises = '/content/exercises/generate';
  static const String contentDailyChallenge = '/content/daily-challenge';
  static const String contentLanguages = '/content/languages';
  static const String contentTopics = '/content/topics';

  // Audio Library
  static const String audioGenerate = '/audio/generate';
  static const String audioSpeakers = '/audio/speakers';
  static String audioSpeaker(int id) => '/audio/speakers/$id';
  static String audioSpeakerRecordings(int id) =>
      '/audio/speakers/$id/recordings';
  static const String audioRecordings = '/audio/recordings';
  static String audioRecording(int id) => '/audio/recordings/$id';
  static String audioRecordingApprove(int id) =>
      '/audio/recordings/$id/approve';
  static const String audioRecordingsUpload = '/audio/recordings/upload';
  static const String audioCollections = '/audio/collections';
  static String audioCollection(int id) => '/audio/collections/$id';
  static String audioCollectionRecordings(int id) =>
      '/audio/collections/$id/recordings';

  // Analytics
  static const String analyticsOverview = '/analytics/overview';
  static const String analyticsbyLanguage = '/analytics/by-language';
  static const String analyticsActivityHistory = '/analytics/activity-history';
  static const String analyticsSkills = '/analytics/skills';
  static const String analyticsAchievements = '/analytics/achievements';
  static const String analyticsCompare = '/analytics/compare';
  static const String analyticsPatterns = '/analytics/patterns';
  static const String analyticsDashboard = '/analytics/dashboard';
}
