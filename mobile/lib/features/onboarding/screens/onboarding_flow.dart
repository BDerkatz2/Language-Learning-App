import 'package:flutter/material.dart';
import '../models/onboarding_state.dart';
import '../services/onboarding_service.dart';
import 'language_selection_screen.dart';
import 'proficiency_screen.dart';
import 'goals_screen.dart';

class OnboardingFlow extends StatefulWidget {
  final VoidCallback onComplete;

  const OnboardingFlow({
    Key? key,
    required this.onComplete,
  }) : super(key: key);

  @override
  State<OnboardingFlow> createState() => _OnboardingFlowState();
}

class _OnboardingFlowState extends State<OnboardingFlow> {
  final _pageController = PageController();
  final _service = OnboardingService();

  int _currentPage = 0;
  String? _selectedLanguage;
  ProficiencyLevel? _proficiencyLevel;
  List<LearningGoal> _learningGoals = [];
  bool _isSubmitting = false;

  @override
  void dispose() {
    _pageController.dispose();
    super.dispose();
  }

  void _nextPage() {
    if (_currentPage < 2) {
      setState(() => _currentPage++);
      _pageController.animateToPage(
        _currentPage,
        duration: const Duration(milliseconds: 300),
        curve: Curves.easeInOut,
      );
    }
  }

  Future<void> _completeOnboarding() async {
    if (_selectedLanguage == null ||
        _proficiencyLevel == null ||
        _learningGoals.isEmpty) {
      return;
    }

    setState(() => _isSubmitting = true);

    try {
      // TODO: Uncomment when backend is ready
      // final request = OnboardingCompleteRequest(
      //   language: _selectedLanguage!,
      //   proficiencyLevel: _proficiencyLevel!,
      //   learningGoals: _learningGoals,
      // );
      // await _service.completeOnboarding(request);

      // For now, just simulate saving locally
      await Future.delayed(const Duration(milliseconds: 500));

      if (mounted) {
        // Show success message
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text('Onboarding completed successfully!'),
            backgroundColor: Colors.green,
          ),
        );
        widget.onComplete();
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Failed to complete onboarding: $e'),
            backgroundColor: Colors.red,
          ),
        );
      }
    } finally {
      if (mounted) {
        setState(() => _isSubmitting = false);
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Stack(
        children: [
          // Progress indicator
          SafeArea(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                children: [
                  Row(
                    children: [
                      IconButton(
                        icon: const Icon(Icons.close),
                        onPressed: () => Navigator.of(context).pop(),
                      ),
                      const SizedBox(width: 8),
                      Expanded(
                        child: LinearProgressIndicator(
                          value: (_currentPage + 1) / 3,
                          backgroundColor: Colors.grey[300],
                          valueColor: AlwaysStoppedAnimation<Color>(
                            Theme.of(context).primaryColor,
                          ),
                        ),
                      ),
                      const SizedBox(width: 8),
                      Text(
                        '${_currentPage + 1}/3',
                        style: TextStyle(
                          color: Colors.grey[600],
                          fontWeight: FontWeight.bold,
                        ),
                      ),
                    ],
                  ),
                ],
              ),
            ),
          ),

          // Pages
          Padding(
            padding: const EdgeInsets.only(top: 80),
            child: PageView(
              controller: _pageController,
              physics: const NeverScrollableScrollPhysics(),
              children: [
                // Step 1: Language Selection
                LanguageSelectionScreen(
                  onLanguageSelected: (language) {
                    setState(() => _selectedLanguage = language);
                    _nextPage();
                  },
                ),

                // Step 2: Proficiency Level
                ProficiencyScreen(
                  onProficiencySelected: (level) {
                    setState(() => _proficiencyLevel = level);
                    _nextPage();
                  },
                ),

                // Step 3: Learning Goals
                GoalsScreen(
                  onGoalsSelected: (goals) {
                    setState(() => _learningGoals = goals);
                    _completeOnboarding();
                  },
                ),
              ],
            ),
          ),

          // Loading overlay
          if (_isSubmitting)
            Container(
              color: Colors.black54,
              child: const Center(
                child: CircularProgressIndicator(),
              ),
            ),
        ],
      ),
    );
  }
}
