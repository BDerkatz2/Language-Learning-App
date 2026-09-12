import 'package:flutter/material.dart';
import '../models/onboarding_state.dart';

class ProficiencyScreen extends StatefulWidget {
  final Function(ProficiencyLevel) onProficiencySelected;

  const ProficiencyScreen({
    Key? key,
    required this.onProficiencySelected,
  }) : super(key: key);

  @override
  State<ProficiencyScreen> createState() => _ProficiencyScreenState();
}

class _ProficiencyScreenState extends State<ProficiencyScreen> {
  ProficiencyLevel? _selectedLevel;

  final _levels = [
    {
      'level': ProficiencyLevel.beginner,
      'title': 'Beginner',
      'icon': Icons.egg_outlined,
      'description': 'I\'m just starting to learn',
      'color': Colors.green,
    },
    {
      'level': ProficiencyLevel.intermediate,
      'title': 'Intermediate',
      'icon': Icons.trending_up,
      'description': 'I can have basic conversations',
      'color': Colors.blue,
    },
    {
      'level': ProficiencyLevel.advanced,
      'title': 'Advanced',
      'icon': Icons.star_outline,
      'description': 'I\'m fluent in most situations',
      'color': Colors.orange,
    },
    {
      'level': ProficiencyLevel.native,
      'title': 'Native',
      'icon': Icons.emoji_events_outlined,
      'description': 'This is my native language',
      'color': Colors.purple,
    },
  ];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Your Level'),
        backgroundColor: Colors.transparent,
        elevation: 0,
      ),
      body: Column(
        children: [
          const Padding(
            padding: EdgeInsets.all(24),
            child: Column(
              children: [
                Text(
                  'What\'s your current level?',
                  style: TextStyle(
                    fontSize: 24,
                    fontWeight: FontWeight.bold,
                  ),
                  textAlign: TextAlign.center,
                ),
                SizedBox(height: 12),
                Text(
                  'This helps us personalize your learning experience',
                  style: TextStyle(
                    fontSize: 16,
                    color: Colors.grey,
                  ),
                  textAlign: TextAlign.center,
                ),
              ],
            ),
          ),
          Expanded(
            child: ListView.builder(
              padding: const EdgeInsets.symmetric(horizontal: 16),
              itemCount: _levels.length,
              itemBuilder: (context, index) {
                final level = _levels[index];
                final isSelected =
                    _selectedLevel == level['level'] as ProficiencyLevel;

                return Padding(
                  padding: const EdgeInsets.only(bottom: 12),
                  child: _ProficiencyCard(
                    title: level['title'] as String,
                    icon: level['icon'] as IconData,
                    description: level['description'] as String,
                    color: level['color'] as Color,
                    isSelected: isSelected,
                    onTap: () {
                      setState(() {
                        _selectedLevel = level['level'] as ProficiencyLevel;
                      });
                    },
                  ),
                );
              },
            ),
          ),
          if (_selectedLevel != null)
            Container(
              padding: const EdgeInsets.all(16),
              decoration: BoxDecoration(
                color: Colors.white,
                boxShadow: [
                  BoxShadow(
                    color: Colors.black.withOpacity(0.05),
                    blurRadius: 10,
                    offset: const Offset(0, -5),
                  ),
                ],
              ),
              child: SafeArea(
                child: SizedBox(
                  width: double.infinity,
                  child: ElevatedButton(
                    onPressed: () {
                      widget.onProficiencySelected(_selectedLevel!);
                    },
                    style: ElevatedButton.styleFrom(
                      padding: const EdgeInsets.symmetric(vertical: 16),
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(12),
                      ),
                    ),
                    child: const Text(
                      'Continue',
                      style: TextStyle(fontSize: 16),
                    ),
                  ),
                ),
              ),
            ),
        ],
      ),
    );
  }
}

class _ProficiencyCard extends StatelessWidget {
  final String title;
  final IconData icon;
  final String description;
  final Color color;
  final bool isSelected;
  final VoidCallback onTap;

  const _ProficiencyCard({
    required this.title,
    required this.icon,
    required this.description,
    required this.color,
    required this.isSelected,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.all(20),
        decoration: BoxDecoration(
          color: isSelected ? color.withOpacity(0.1) : Colors.grey[50],
          borderRadius: BorderRadius.circular(16),
          border: Border.all(
            color: isSelected ? color : Colors.grey[300]!,
            width: isSelected ? 2 : 1,
          ),
        ),
        child: Row(
          children: [
            Container(
              width: 56,
              height: 56,
              decoration: BoxDecoration(
                color: isSelected ? color : Colors.grey[300],
                borderRadius: BorderRadius.circular(12),
              ),
              child: Icon(
                icon,
                size: 32,
                color: isSelected ? Colors.white : Colors.grey[600],
              ),
            ),
            const SizedBox(width: 16),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    title,
                    style: TextStyle(
                      fontSize: 18,
                      fontWeight: FontWeight.bold,
                      color: isSelected ? color : Colors.black87,
                    ),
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
            if (isSelected)
              Icon(
                Icons.check_circle,
                color: color,
                size: 28,
              ),
          ],
        ),
      ),
    );
  }
}
