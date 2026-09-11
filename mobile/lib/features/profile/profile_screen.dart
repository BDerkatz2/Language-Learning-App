import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../core/router/app_router.dart';
import 'models/language.dart';
import 'screens/language_selection_screen.dart';

// User profile provider (mock data)
final userProfileProvider = StateProvider<UserProfile>((ref) {
  return UserProfile(
    name: 'John Doe',
    email: 'john.doe@example.com',
    nativeLanguage: 'English',
    learningLanguages: ['Spanish', 'French'],
    profileImageUrl: null,
    currentStreak: 7,
    longestStreak: 24,
    totalXP: 1250,
    level: 8,
    achievements: [
      Achievement('First Steps', 'Complete your first lesson', true),
      Achievement('Week Warrior', 'Maintain a 7-day streak', true),
      Achievement('Vocabulary Master', 'Learn 100 words', false),
      Achievement('Speaking Pro', 'Complete 10 speaking exercises', false),
      Achievement('Perfect Score', 'Get 100% on a quiz', true),
    ],
    goals: LearningGoals(
      dailyXPGoal: 50,
      weeklyLessonsGoal: 10,
      monthlyGoal: 'Complete beginner level',
      learningSpeed: LearningSpeed.moderate,
      focusAreas: ['Speaking', 'Vocabulary'],
    ),
    friends: [
      Friend('Sarah Johnson', 'sarah.jpg', 1450, true),
      Friend('Mike Chen', 'mike.jpg', 980, false),
      Friend('Emma Davis', 'emma.jpg', 1320, true),
    ],
    stats: LearningStats(
      totalLessonsCompleted: 42,
      speakingExercises: 18,
      writingExercises: 24,
      listeningExercises: 15,
      gamesPlayed: 31,
      totalStudyTime: Duration(hours: 12, minutes: 34),
    ),
  );
});

class ProfileScreen extends ConsumerWidget {
  const ProfileScreen({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final profile = ref.watch(userProfileProvider);

    return Scaffold(
      body: CustomScrollView(
        slivers: [
          // App bar with profile header
          SliverAppBar(
            expandedHeight: 200,
            pinned: true,
            flexibleSpace: FlexibleSpaceBar(
              background: Container(
                decoration: BoxDecoration(
                  gradient: LinearGradient(
                    begin: Alignment.topLeft,
                    end: Alignment.bottomRight,
                    colors: [Colors.blue.shade400, Colors.purple.shade400],
                  ),
                ),
                child: SafeArea(
                  child: Column(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      const SizedBox(height: 20),
                      // Profile picture
                      Stack(
                        children: [
                          CircleAvatar(
                            radius: 50,
                            backgroundColor: Colors.white,
                            child: CircleAvatar(
                              radius: 48,
                              backgroundColor: Colors.blue.shade200,
                              child: Text(
                                profile.name.substring(0, 1),
                                style: const TextStyle(
                                  fontSize: 40,
                                  fontWeight: FontWeight.bold,
                                  color: Colors.white,
                                ),
                              ),
                            ),
                          ),
                          Positioned(
                            bottom: 0,
                            right: 0,
                            child: GestureDetector(
                              onTap: () {
                                // TODO: Edit profile picture
                              },
                              child: Container(
                                padding: const EdgeInsets.all(6),
                                decoration: const BoxDecoration(
                                  color: Colors.white,
                                  shape: BoxShape.circle,
                                ),
                                child: const Icon(
                                  Icons.camera_alt,
                                  size: 18,
                                  color: Colors.blue,
                                ),
                              ),
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 12),
                      Text(
                        profile.name,
                        style: const TextStyle(
                          fontSize: 24,
                          fontWeight: FontWeight.bold,
                          color: Colors.white,
                        ),
                      ),
                      Text(
                        'Level ${profile.level} • ${profile.totalXP} XP',
                        style: const TextStyle(
                          fontSize: 16,
                          color: Colors.white70,
                        ),
                      ),
                    ],
                  ),
                ),
              ),
            ),
          ),

          // Profile content
          SliverPadding(
            padding: const EdgeInsets.all(16),
            sliver: SliverList(
              delegate: SliverChildListDelegate([
                // Language info
                _buildLanguageSection(context, profile),
                const SizedBox(height: 16),

                // Change Language Card
                _buildChangeLanguageCard(context),
                const SizedBox(height: 16),

                // Stats cards
                _buildStatsSection(profile),
                const SizedBox(height: 16),

                // Goals section
                _buildGoalsSection(context, profile),
                const SizedBox(height: 16),

                // Achievements
                _buildAchievementsSection(context, profile),
                const SizedBox(height: 16),

                // Friends
                _buildFriendsSection(context, profile),
                const SizedBox(height: 16),

                // Detailed stats
                _buildDetailedStatsSection(profile),
                const SizedBox(height: 16),

                // Settings buttons
                _buildSettingsButtons(context, ref),
                const SizedBox(height: 32),
              ]),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildLanguageSection(BuildContext context, UserProfile profile) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Row(
              children: [
                Icon(Icons.language, color: Colors.blue),
                SizedBox(width: 8),
                Text(
                  'Languages',
                  style: TextStyle(
                    fontSize: 18,
                    fontWeight: FontWeight.bold,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 16),
            _buildLanguageItem(
              'Native',
              profile.nativeLanguage,
              Colors.green,
            ),
            const SizedBox(height: 12),
            const Text(
              'Learning:',
              style: TextStyle(
                fontWeight: FontWeight.w600,
                color: Colors.grey,
              ),
            ),
            const SizedBox(height: 8),
            ...profile.learningLanguages.map(
              (lang) => Padding(
                padding: const EdgeInsets.only(bottom: 8),
                child: _buildLanguageItem('', lang, Colors.blue),
              ),
            ),
            const SizedBox(height: 8),
            TextButton.icon(
              onPressed: () {
                // TODO: Add language
              },
              icon: const Icon(Icons.add),
              label: const Text('Add Language'),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildChangeLanguageCard(BuildContext context) {
    return Card(
      child: InkWell(
        onTap: () {
          Navigator.of(context).push(
            MaterialPageRoute(
              builder: (context) => Scaffold(
                appBar: AppBar(
                  title: const Text('Change Learning Language'),
                  leading: IconButton(
                    icon: const Icon(Icons.arrow_back),
                    onPressed: () => Navigator.of(context).pop(),
                  ),
                ),
                body: LanguageSelectionScreen(
                  onLanguageSelected: (Language language) {
                    // TODO: Update user's learning language
                    ScaffoldMessenger.of(context).showSnackBar(
                      SnackBar(
                        content: Text(
                            'Learning language changed to ${language.name}'),
                        backgroundColor: Colors.green,
                      ),
                    );
                    Navigator.of(context).pop();
                  },
                ),
              ),
            ),
          );
        },
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Row(
            children: [
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: Colors.blue.withOpacity(0.1),
                  borderRadius: BorderRadius.circular(12),
                ),
                child: const Icon(
                  Icons.translate,
                  color: Colors.blue,
                  size: 28,
                ),
              ),
              const SizedBox(width: 16),
              const Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'Change Learning Language',
                      style: TextStyle(
                        fontSize: 16,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                    SizedBox(height: 4),
                    Text(
                      'Choose from 88 languages including dialects',
                      style: TextStyle(
                        fontSize: 12,
                        color: Colors.grey,
                      ),
                    ),
                  ],
                ),
              ),
              const Icon(Icons.chevron_right, color: Colors.grey),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildLanguageItem(String label, String language, Color color) {
    return Row(
      children: [
        if (label.isNotEmpty) ...[
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
            decoration: BoxDecoration(
              color: color.withOpacity(0.2),
              borderRadius: BorderRadius.circular(8),
            ),
            child: Text(
              label,
              style: TextStyle(
                color: color,
                fontSize: 12,
                fontWeight: FontWeight.bold,
              ),
            ),
          ),
          const SizedBox(width: 12),
        ],
        const Icon(Icons.flag, size: 20),
        const SizedBox(width: 8),
        Text(
          language,
          style: const TextStyle(
            fontSize: 16,
            fontWeight: FontWeight.w600,
          ),
        ),
      ],
    );
  }

  Widget _buildStatsSection(UserProfile profile) {
    return Row(
      children: [
        Expanded(
          child: _buildStatCard(
            'Current Streak',
            '${profile.currentStreak}',
            Icons.local_fire_department,
            Colors.orange,
            'days',
          ),
        ),
        const SizedBox(width: 12),
        Expanded(
          child: _buildStatCard(
            'Longest Streak',
            '${profile.longestStreak}',
            Icons.emoji_events,
            Colors.amber,
            'days',
          ),
        ),
      ],
    );
  }

  Widget _buildStatCard(
      String label, String value, IconData icon, Color color, String suffix) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          children: [
            Icon(icon, color: color, size: 32),
            const SizedBox(height: 8),
            Text(
              value,
              style: TextStyle(
                fontSize: 28,
                fontWeight: FontWeight.bold,
                color: color,
              ),
            ),
            Text(
              suffix,
              style: const TextStyle(
                fontSize: 12,
                color: Colors.grey,
              ),
            ),
            const SizedBox(height: 4),
            Text(
              label,
              style: const TextStyle(
                fontSize: 14,
                fontWeight: FontWeight.w500,
              ),
              textAlign: TextAlign.center,
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildGoalsSection(BuildContext context, UserProfile profile) {
    final goals = profile.goals;
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                const Row(
                  children: [
                    Icon(Icons.flag, color: Colors.blue),
                    SizedBox(width: 8),
                    Text(
                      'Learning Goals',
                      style: TextStyle(
                        fontSize: 18,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ],
                ),
                IconButton(
                  icon: const Icon(Icons.edit),
                  onPressed: () {
                    // TODO: Edit goals
                  },
                ),
              ],
            ),
            const SizedBox(height: 16),
            _buildGoalItem(
              'Daily XP',
              '${goals.dailyXPGoal} XP',
              Icons.star,
              Colors.amber,
            ),
            const SizedBox(height: 12),
            _buildGoalItem(
              'Weekly Lessons',
              '${goals.weeklyLessonsGoal} lessons',
              Icons.book,
              Colors.blue,
            ),
            const SizedBox(height: 12),
            _buildGoalItem(
              'Monthly Goal',
              goals.monthlyGoal,
              Icons.calendar_month,
              Colors.green,
            ),
            const SizedBox(height: 16),
            const Divider(),
            const SizedBox(height: 16),
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                const Text(
                  'Learning Speed',
                  style: TextStyle(
                    fontWeight: FontWeight.w600,
                    fontSize: 14,
                  ),
                ),
                Container(
                  padding:
                      const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                  decoration: BoxDecoration(
                    color: Colors.purple.withOpacity(0.2),
                    borderRadius: BorderRadius.circular(20),
                  ),
                  child: Text(
                    goals.learningSpeed.name.toUpperCase(),
                    style: const TextStyle(
                      color: Colors.purple,
                      fontWeight: FontWeight.bold,
                      fontSize: 12,
                    ),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 16),
            const Text(
              'Focus Areas',
              style: TextStyle(
                fontWeight: FontWeight.w600,
                fontSize: 14,
              ),
            ),
            const SizedBox(height: 8),
            Wrap(
              spacing: 8,
              runSpacing: 8,
              children: goals.focusAreas.map((area) {
                return Chip(
                  label: Text(area),
                  backgroundColor: Colors.blue.withOpacity(0.1),
                  labelStyle: const TextStyle(color: Colors.blue),
                );
              }).toList(),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildGoalItem(
      String label, String value, IconData icon, Color color) {
    return Row(
      children: [
        Icon(icon, color: color, size: 20),
        const SizedBox(width: 12),
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                label,
                style: const TextStyle(
                  fontSize: 12,
                  color: Colors.grey,
                ),
              ),
              Text(
                value,
                style: const TextStyle(
                  fontSize: 16,
                  fontWeight: FontWeight.w600,
                ),
              ),
            ],
          ),
        ),
      ],
    );
  }

  Widget _buildAchievementsSection(BuildContext context, UserProfile profile) {
    final unlockedCount =
        profile.achievements.where((a) => a.isUnlocked).length;
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Row(
                  children: [
                    const Icon(Icons.emoji_events, color: Colors.amber),
                    const SizedBox(width: 8),
                    Text(
                      'Achievements ($unlockedCount/${profile.achievements.length})',
                      style: const TextStyle(
                        fontSize: 18,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ],
                ),
                TextButton(
                  onPressed: () {
                    // TODO: View all achievements
                  },
                  child: const Text('View All'),
                ),
              ],
            ),
            const SizedBox(height: 12),
            ...profile.achievements.take(3).map((achievement) {
              return Padding(
                padding: const EdgeInsets.only(bottom: 12),
                child: Row(
                  children: [
                    Icon(
                      achievement.isUnlocked ? Icons.check_circle : Icons.lock,
                      color:
                          achievement.isUnlocked ? Colors.green : Colors.grey,
                      size: 32,
                    ),
                    const SizedBox(width: 12),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            achievement.title,
                            style: TextStyle(
                              fontSize: 16,
                              fontWeight: FontWeight.w600,
                              color: achievement.isUnlocked
                                  ? Colors.black
                                  : Colors.grey,
                            ),
                          ),
                          Text(
                            achievement.description,
                            style: TextStyle(
                              fontSize: 12,
                              color: Colors.grey[600],
                            ),
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
              );
            }),
          ],
        ),
      ),
    );
  }

  Widget _buildFriendsSection(BuildContext context, UserProfile profile) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Row(
                  children: [
                    const Icon(Icons.people, color: Colors.blue),
                    const SizedBox(width: 8),
                    Text(
                      'Friends (${profile.friends.length})',
                      style: const TextStyle(
                        fontSize: 18,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ],
                ),
                IconButton(
                  icon: const Icon(Icons.person_add),
                  onPressed: () {
                    // TODO: Add friend
                  },
                ),
              ],
            ),
            const SizedBox(height: 12),
            ...profile.friends.map((friend) {
              return ListTile(
                contentPadding: EdgeInsets.zero,
                leading: CircleAvatar(
                  backgroundColor: Colors.blue.shade200,
                  child: Text(friend.name.substring(0, 1)),
                ),
                title: Text(friend.name),
                subtitle: Text('${friend.xp} XP'),
                trailing: friend.isOnline
                    ? Container(
                        width: 12,
                        height: 12,
                        decoration: const BoxDecoration(
                          color: Colors.green,
                          shape: BoxShape.circle,
                        ),
                      )
                    : null,
              );
            }),
          ],
        ),
      ),
    );
  }

  Widget _buildDetailedStatsSection(UserProfile profile) {
    final stats = profile.stats;
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Row(
              children: [
                Icon(Icons.bar_chart, color: Colors.blue),
                SizedBox(width: 8),
                Text(
                  'Practice Statistics',
                  style: TextStyle(
                    fontSize: 18,
                    fontWeight: FontWeight.bold,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 16),
            _buildStatRow(
                'Total Lessons', '${stats.totalLessonsCompleted}', Icons.book),
            _buildStatRow('Speaking', '${stats.speakingExercises}', Icons.mic),
            _buildStatRow('Writing', '${stats.writingExercises}', Icons.edit),
            _buildStatRow(
                'Listening', '${stats.listeningExercises}', Icons.headphones),
            _buildStatRow('Games Played', '${stats.gamesPlayed}', Icons.games),
            const Divider(),
            _buildStatRow(
              'Total Study Time',
              '${stats.totalStudyTime.inHours}h ${stats.totalStudyTime.inMinutes % 60}m',
              Icons.timer,
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildStatRow(String label, String value, IconData icon) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Row(
            children: [
              Icon(icon, size: 20, color: Colors.grey[600]),
              const SizedBox(width: 12),
              Text(
                label,
                style: const TextStyle(fontSize: 16),
              ),
            ],
          ),
          Text(
            value,
            style: const TextStyle(
              fontSize: 16,
              fontWeight: FontWeight.bold,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildSettingsButtons(BuildContext context, WidgetRef ref) {
    return Column(
      children: [
        ListTile(
          leading: const Icon(Icons.settings),
          title: const Text('Account Settings'),
          trailing: const Icon(Icons.arrow_forward_ios, size: 16),
          onTap: () {
            // TODO: Navigate to settings
          },
        ),
        ListTile(
          leading: const Icon(Icons.notifications),
          title: const Text('Notifications'),
          trailing: const Icon(Icons.arrow_forward_ios, size: 16),
          onTap: () {
            // TODO: Navigate to notifications settings
          },
        ),
        ListTile(
          leading: const Icon(Icons.help_outline),
          title: const Text('Help & Support'),
          trailing: const Icon(Icons.arrow_forward_ios, size: 16),
          onTap: () {
            // TODO: Navigate to help
          },
        ),
        const Divider(),
        ListTile(
          leading: const Icon(Icons.logout, color: Colors.red),
          title: const Text('Sign Out', style: TextStyle(color: Colors.red)),
          onTap: () {
            ref.read(authStateProvider.notifier).state = false;
            ref.read(currentRouteProvider.notifier).state = '/login';
          },
        ),
      ],
    );
  }
}

// Models
class UserProfile {
  final String name;
  final String email;
  final String nativeLanguage;
  final List<String> learningLanguages;
  final String? profileImageUrl;
  final int currentStreak;
  final int longestStreak;
  final int totalXP;
  final int level;
  final List<Achievement> achievements;
  final LearningGoals goals;
  final List<Friend> friends;
  final LearningStats stats;

  UserProfile({
    required this.name,
    required this.email,
    required this.nativeLanguage,
    required this.learningLanguages,
    this.profileImageUrl,
    required this.currentStreak,
    required this.longestStreak,
    required this.totalXP,
    required this.level,
    required this.achievements,
    required this.goals,
    required this.friends,
    required this.stats,
  });
}

class Achievement {
  final String title;
  final String description;
  final bool isUnlocked;

  Achievement(this.title, this.description, this.isUnlocked);
}

enum LearningSpeed { slow, moderate, fast }

class LearningGoals {
  final int dailyXPGoal;
  final int weeklyLessonsGoal;
  final String monthlyGoal;
  final LearningSpeed learningSpeed;
  final List<String> focusAreas;

  LearningGoals({
    required this.dailyXPGoal,
    required this.weeklyLessonsGoal,
    required this.monthlyGoal,
    required this.learningSpeed,
    required this.focusAreas,
  });
}

class Friend {
  final String name;
  final String avatarUrl;
  final int xp;
  final bool isOnline;

  Friend(this.name, this.avatarUrl, this.xp, this.isOnline);
}

class LearningStats {
  final int totalLessonsCompleted;
  final int speakingExercises;
  final int writingExercises;
  final int listeningExercises;
  final int gamesPlayed;
  final Duration totalStudyTime;

  LearningStats({
    required this.totalLessonsCompleted,
    required this.speakingExercises,
    required this.writingExercises,
    required this.listeningExercises,
    required this.gamesPlayed,
    required this.totalStudyTime,
  });
}
