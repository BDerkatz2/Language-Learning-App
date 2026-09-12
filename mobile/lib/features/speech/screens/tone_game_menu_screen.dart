import 'package:flutter/material.dart';
import '../models/tone_game_models.dart';
import 'tone_matching_game_screen.dart';
import 'minimal_pair_game_screen.dart';

class ToneGameMenuScreen extends StatefulWidget {
  const ToneGameMenuScreen({super.key});

  @override
  State<ToneGameMenuScreen> createState() => _ToneGameMenuScreenState();
}

class _ToneGameMenuScreenState extends State<ToneGameMenuScreen> {
  DifficultyLevel _selectedDifficulty = DifficultyLevel.beginner;
  String _selectedLanguage = 'mandarin';

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Tone Practice Games'),
        backgroundColor: Colors.deepPurple,
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            _buildHeader(),
            const SizedBox(height: 24),
            _buildSettingsCard(),
            const SizedBox(height: 24),
            const Text(
              'Select a Game',
              style: TextStyle(fontSize: 24, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 16),
            _buildGameCard(
              title: 'Tone Matching',
              description: 'Listen to native speakers and match their tones',
              icon: Icons.mic,
              color: Colors.blue,
              onTap: () => _startGame(GameType.toneMatching),
            ),
            const SizedBox(height: 16),
            _buildGameCard(
              title: 'Minimal Pairs',
              description: 'Distinguish between similar-sounding tones',
              icon: Icons.hearing,
              color: Colors.purple,
              onTap: () => _startGame(GameType.minimalPairs),
            ),
            const SizedBox(height: 16),
            _buildGameCard(
              title: 'Tone Sandhi',
              description: 'Master tone changes in context',
              icon: Icons.psychology,
              color: Colors.orange,
              onTap: () => _showComingSoon('Tone Sandhi'),
              isComingSoon: true,
            ),
            const SizedBox(height: 24),
            _buildLeaderboardCard(),
          ],
        ),
      ),
    );
  }

  Widget _buildHeader() {
    return Card(
      elevation: 4,
      color: Colors.deepPurple[50],
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          children: [
            const Icon(
              Icons.games,
              size: 64,
              color: Colors.deepPurple,
            ),
            const SizedBox(height: 12),
            const Text(
              'Practice Your Tones',
              style: TextStyle(
                fontSize: 24,
                fontWeight: FontWeight.bold,
                color: Colors.deepPurple,
              ),
            ),
            const SizedBox(height: 8),
            Text(
              'Improve your tone accuracy through fun games',
              style: TextStyle(
                fontSize: 16,
                color: Colors.grey[700],
              ),
              textAlign: TextAlign.center,
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildSettingsCard() {
    return Card(
      elevation: 4,
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text(
              'Settings',
              style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 16),
            const Text('Language',
                style: TextStyle(fontSize: 14, color: Colors.grey)),
            const SizedBox(height: 8),
            DropdownButtonFormField<String>(
              initialValue: _selectedLanguage,
              decoration: InputDecoration(
                border: const OutlineInputBorder(),
                contentPadding:
                    const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
                filled: true,
                fillColor: Colors.grey[100],
              ),
              items: const [
                DropdownMenuItem(
                    value: 'mandarin', child: Text('Mandarin Chinese')),
                DropdownMenuItem(
                    value: 'vietnamese', child: Text('Vietnamese')),
                DropdownMenuItem(value: 'thai', child: Text('Thai')),
                DropdownMenuItem(value: 'cantonese', child: Text('Cantonese')),
              ],
              onChanged: (value) {
                setState(() => _selectedLanguage = value!);
              },
            ),
            const SizedBox(height: 16),
            const Text('Difficulty',
                style: TextStyle(fontSize: 14, color: Colors.grey)),
            const SizedBox(height: 8),
            SegmentedButton<DifficultyLevel>(
              selected: {_selectedDifficulty},
              onSelectionChanged: (Set<DifficultyLevel> selected) {
                setState(() => _selectedDifficulty = selected.first);
              },
              segments: const [
                ButtonSegment(
                  value: DifficultyLevel.beginner,
                  label: Text('Beginner'),
                  icon: Icon(Icons.sentiment_satisfied),
                ),
                ButtonSegment(
                  value: DifficultyLevel.intermediate,
                  label: Text('Intermediate'),
                  icon: Icon(Icons.trending_up),
                ),
                ButtonSegment(
                  value: DifficultyLevel.advanced,
                  label: Text('Advanced'),
                  icon: Icon(Icons.emoji_events),
                ),
                ButtonSegment(
                  value: DifficultyLevel.expert,
                  label: Text('Expert'),
                  icon: Icon(Icons.military_tech),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildGameCard({
    required String title,
    required String description,
    required IconData icon,
    required Color color,
    required VoidCallback onTap,
    bool isComingSoon = false,
  }) {
    return Card(
      elevation: 4,
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(12),
        child: Padding(
          padding: const EdgeInsets.all(16.0),
          child: Row(
            children: [
              Container(
                width: 64,
                height: 64,
                decoration: BoxDecoration(
                  color: color.withOpacity(0.2),
                  shape: BoxShape.circle,
                ),
                child: Icon(icon, size: 32, color: color),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        Text(
                          title,
                          style: const TextStyle(
                            fontSize: 18,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                        if (isComingSoon) ...[
                          const SizedBox(width: 8),
                          Container(
                            padding: const EdgeInsets.symmetric(
                                horizontal: 8, vertical: 2),
                            decoration: BoxDecoration(
                              color: Colors.amber,
                              borderRadius: BorderRadius.circular(12),
                            ),
                            child: const Text(
                              'Coming Soon',
                              style: TextStyle(
                                  fontSize: 10, fontWeight: FontWeight.bold),
                            ),
                          ),
                        ],
                      ],
                    ),
                    const SizedBox(height: 4),
                    Text(
                      description,
                      style: TextStyle(
                        fontSize: 14,
                        color: Colors.grey[600],
                      ),
                    ),
                  ],
                ),
              ),
              const Icon(Icons.arrow_forward_ios, size: 20),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildLeaderboardCard() {
    return Card(
      elevation: 4,
      color: Colors.amber[50],
      child: InkWell(
        onTap: () => _showComingSoon('Leaderboards'),
        borderRadius: BorderRadius.circular(12),
        child: Padding(
          padding: const EdgeInsets.all(16.0),
          child: Row(
            children: [
              const Icon(Icons.leaderboard, size: 32, color: Colors.amber),
              const SizedBox(width: 16),
              const Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'Leaderboards',
                      style:
                          TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
                    ),
                    SizedBox(height: 4),
                    Text(
                      'See how you rank against other learners',
                      style: TextStyle(fontSize: 14, color: Colors.grey),
                    ),
                  ],
                ),
              ),
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                decoration: BoxDecoration(
                  color: Colors.amber,
                  borderRadius: BorderRadius.circular(12),
                ),
                child: const Text(
                  'Coming Soon',
                  style: TextStyle(fontSize: 12, fontWeight: FontWeight.bold),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  void _startGame(GameType type) {
    Widget screen;

    switch (type) {
      case GameType.toneMatching:
        screen = ToneMatchingGameScreen(
          language: _selectedLanguage,
          difficulty: _selectedDifficulty,
        );
        break;
      case GameType.minimalPairs:
        screen = MinimalPairGameScreen(
          language: _selectedLanguage,
          difficulty: _selectedDifficulty,
        );
        break;
      case GameType.toneSandhi:
        _showComingSoon('Tone Sandhi');
        return;
    }

    Navigator.of(context).push(
      MaterialPageRoute(builder: (context) => screen),
    );
  }

  void _showComingSoon(String feature) {
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Coming Soon'),
        content: Text('$feature will be available in a future update!'),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(context).pop(),
            child: const Text('OK'),
          ),
        ],
      ),
    );
  }
}
