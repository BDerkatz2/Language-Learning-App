import 'package:flutter/material.dart';
import '../services/offline_tone_service.dart';
import '../models/tone_progress_model.dart';
import 'package:fl_chart/fl_chart.dart';

class ToneProgressScreen extends StatefulWidget {
  final String userId;
  final String? language;

  const ToneProgressScreen({
    Key? key,
    required this.userId,
    this.language,
  }) : super(key: key);

  @override
  State<ToneProgressScreen> createState() => _ToneProgressScreenState();
}

class _ToneProgressScreenState extends State<ToneProgressScreen> {
  final OfflineToneService _offlineService = OfflineToneService();
  List<ToneProgressModel> _progressList = [];
  Map<String, dynamic> _statistics = {};
  bool _isLoading = true;
  String? _selectedLanguage;

  @override
  void initState() {
    super.initState();
    _selectedLanguage = widget.language;
    _loadProgress();
  }

  Future<void> _loadProgress() async {
    setState(() => _isLoading = true);

    try {
      final progress = _selectedLanguage != null
          ? await _offlineService.getProgressByLanguage(
              widget.userId,
              _selectedLanguage!,
            )
          : await _offlineService.getAllProgress(widget.userId);

      final stats = await _offlineService.getUserStatistics(widget.userId);

      setState(() {
        _progressList = progress;
        _statistics = stats;
        _isLoading = false;
      });
    } catch (e) {
      setState(() => _isLoading = false);
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Error loading progress: $e')),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Tone Practice Progress'),
        actions: [
          if (_statistics['languagesStudied'] != null &&
              (_statistics['languagesStudied'] as List).length > 1)
            PopupMenuButton<String>(
              icon: const Icon(Icons.language),
              onSelected: (language) {
                setState(() => _selectedLanguage = language);
                _loadProgress();
              },
              itemBuilder: (context) {
                final languages = [
                  'All Languages',
                  ...(_statistics['languagesStudied'] as List)
                ];
                return languages.map<PopupMenuEntry<String>>((lang) {
                  return PopupMenuItem<String>(
                    value: lang == 'All Languages' ? null : lang.toString(),
                    child: Text(lang.toString()),
                  );
                }).toList();
              },
            ),
        ],
      ),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : RefreshIndicator(
              onRefresh: _loadProgress,
              child: SingleChildScrollView(
                padding: const EdgeInsets.all(16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    _buildStatisticsCard(),
                    const SizedBox(height: 16),
                    _buildProgressChart(),
                    const SizedBox(height: 16),
                    _buildProgressList(),
                  ],
                ),
              ),
            ),
    );
  }

  Widget _buildStatisticsCard() {
    return Card(
      elevation: 4,
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text(
              'Overall Statistics',
              style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 16),
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceAround,
              children: [
                _buildStatItem(
                  'Total\nAttempts',
                  _statistics['totalAttempts']?.toString() ?? '0',
                  Icons.mic,
                  Colors.blue,
                ),
                _buildStatItem(
                  'Average\nScore',
                  '${(_statistics['averageScore'] ?? 0.0).toStringAsFixed(1)}%',
                  Icons.trending_up,
                  Colors.green,
                ),
                _buildStatItem(
                  'Best\nScore',
                  '${(_statistics['bestScore'] ?? 0.0).toStringAsFixed(1)}%',
                  Icons.star,
                  Colors.amber,
                ),
                _buildStatItem(
                  'Phrases',
                  _statistics['totalPhrases']?.toString() ?? '0',
                  Icons.library_books,
                  Colors.purple,
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildStatItem(
      String label, String value, IconData icon, Color color) {
    return Column(
      children: [
        Icon(icon, size: 32, color: color),
        const SizedBox(height: 8),
        Text(
          value,
          style: TextStyle(
            fontSize: 20,
            fontWeight: FontWeight.bold,
            color: color,
          ),
        ),
        Text(
          label,
          textAlign: TextAlign.center,
          style: TextStyle(
            fontSize: 12,
            color: Colors.grey[600],
          ),
        ),
      ],
    );
  }

  Widget _buildProgressChart() {
    if (_progressList.isEmpty) {
      return const SizedBox.shrink();
    }

    final chartData = _progressList.take(10).toList().reversed.map((progress) {
      return FlSpot(
        _progressList.indexOf(progress).toDouble(),
        progress.averageScore,
      );
    }).toList();

    return Card(
      elevation: 4,
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text(
              'Progress Over Time',
              style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 24),
            SizedBox(
              height: 200,
              child: LineChart(
                LineChartData(
                  gridData: FlGridData(show: true),
                  titlesData: FlTitlesData(
                    leftTitles: AxisTitles(
                      sideTitles: SideTitles(
                        showTitles: true,
                        reservedSize: 40,
                      ),
                    ),
                    bottomTitles: AxisTitles(
                      sideTitles: SideTitles(showTitles: false),
                    ),
                    topTitles: AxisTitles(
                      sideTitles: SideTitles(showTitles: false),
                    ),
                    rightTitles: AxisTitles(
                      sideTitles: SideTitles(showTitles: false),
                    ),
                  ),
                  borderData: FlBorderData(show: true),
                  minY: 0,
                  maxY: 100,
                  lineBarsData: [
                    LineChartBarData(
                      spots: chartData,
                      isCurved: true,
                      color: Colors.blue,
                      barWidth: 3,
                      dotData: FlDotData(show: true),
                      belowBarData: BarAreaData(
                        show: true,
                        color: Colors.blue.withOpacity(0.2),
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildProgressList() {
    if (_progressList.isEmpty) {
      return Card(
        child: Padding(
          padding: const EdgeInsets.all(32),
          child: Column(
            children: [
              Icon(Icons.mic_off, size: 64, color: Colors.grey[400]),
              const SizedBox(height: 16),
              Text(
                'No practice history yet',
                style: TextStyle(fontSize: 16, color: Colors.grey[600]),
              ),
              const SizedBox(height: 8),
              const Text(
                'Start practicing to see your progress here',
                style: TextStyle(fontSize: 14, color: Colors.grey),
              ),
            ],
          ),
        ),
      );
    }

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text(
          'Practice History',
          style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
        ),
        const SizedBox(height: 12),
        ...List.generate(_progressList.length, (index) {
          final progress = _progressList[index];
          return _buildProgressCard(progress);
        }),
      ],
    );
  }

  Widget _buildProgressCard(ToneProgressModel progress) {
    final improvement = progress.attemptCount > 1
        ? progress.bestScore - progress.attempts.first.score
        : 0.0;

    return Card(
      margin: const EdgeInsets.only(bottom: 12),
      child: InkWell(
        onTap: () => _showProgressDetails(progress),
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Expanded(
                    child: Text(
                      progress.phrase,
                      style: const TextStyle(
                        fontSize: 18,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ),
                  Container(
                    padding: const EdgeInsets.symmetric(
                      horizontal: 12,
                      vertical: 6,
                    ),
                    decoration: BoxDecoration(
                      color: Colors.blue[100],
                      borderRadius: BorderRadius.circular(16),
                    ),
                    child: Text(
                      progress.language,
                      style: TextStyle(
                        fontSize: 12,
                        color: Colors.blue[900],
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 12),
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        'Attempts: ${progress.attemptCount}',
                        style: const TextStyle(fontSize: 14),
                      ),
                      Text(
                        'Avg: ${progress.averageScore.toStringAsFixed(1)}%',
                        style: const TextStyle(fontSize: 14),
                      ),
                    ],
                  ),
                  Column(
                    crossAxisAlignment: CrossAxisAlignment.end,
                    children: [
                      Row(
                        children: [
                          const Icon(Icons.star, size: 20, color: Colors.amber),
                          const SizedBox(width: 4),
                          Text(
                            '${progress.bestScore.toStringAsFixed(1)}%',
                            style: const TextStyle(
                              fontSize: 18,
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                        ],
                      ),
                      if (improvement > 0)
                        Row(
                          children: [
                            const Icon(Icons.trending_up,
                                size: 16, color: Colors.green),
                            Text(
                              '+${improvement.toStringAsFixed(1)}%',
                              style: const TextStyle(
                                fontSize: 12,
                                color: Colors.green,
                              ),
                            ),
                          ],
                        ),
                    ],
                  ),
                ],
              ),
              const SizedBox(height: 8),
              Text(
                'Last practiced: ${_formatDate(progress.lastAttempt)}',
                style: TextStyle(fontSize: 12, color: Colors.grey[600]),
              ),
            ],
          ),
        ),
      ),
    );
  }

  void _showProgressDetails(ToneProgressModel progress) {
    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      builder: (context) => DraggableScrollableSheet(
        initialChildSize: 0.7,
        maxChildSize: 0.9,
        minChildSize: 0.5,
        builder: (context, scrollController) {
          return Container(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Text(
                  progress.phrase,
                  style: const TextStyle(
                      fontSize: 24, fontWeight: FontWeight.bold),
                ),
                const SizedBox(height: 8),
                Text(
                  '${progress.language} • ${progress.attemptCount} attempts',
                  style: TextStyle(fontSize: 14, color: Colors.grey[600]),
                ),
                const Divider(height: 24),
                const Text(
                  'Attempt History',
                  style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
                ),
                const SizedBox(height: 12),
                Expanded(
                  child: ListView.builder(
                    controller: scrollController,
                    itemCount: progress.attempts.length,
                    itemBuilder: (context, index) {
                      final attempt = progress
                          .attempts[progress.attempts.length - 1 - index];
                      return Card(
                        child: ListTile(
                          leading: CircleAvatar(
                            backgroundColor: _getScoreColor(attempt.score),
                            child: Text(
                              '${index + 1}',
                              style: const TextStyle(color: Colors.white),
                            ),
                          ),
                          title: Text('${attempt.score.toStringAsFixed(1)}%'),
                          subtitle: Text(_formatDateTime(attempt.timestamp)),
                          trailing: Icon(
                            attempt.score >= 80
                                ? Icons.check_circle
                                : Icons.info_outline,
                            color: _getScoreColor(attempt.score),
                          ),
                        ),
                      );
                    },
                  ),
                ),
              ],
            ),
          );
        },
      ),
    );
  }

  Color _getScoreColor(double score) {
    if (score >= 90) return Colors.green;
    if (score >= 75) return Colors.lightGreen;
    if (score >= 60) return Colors.orange;
    return Colors.red;
  }

  String _formatDate(DateTime date) {
    final now = DateTime.now();
    final diff = now.difference(date);

    if (diff.inDays == 0) return 'Today';
    if (diff.inDays == 1) return 'Yesterday';
    if (diff.inDays < 7) return '${diff.inDays} days ago';
    return '${date.day}/${date.month}/${date.year}';
  }

  String _formatDateTime(DateTime date) {
    return '${date.day}/${date.month}/${date.year} ${date.hour}:${date.minute.toString().padLeft(2, '0')}';
  }
}
