import 'package:flutter/material.dart';
import '../../profile/models/language.dart';
import '../../profile/screens/language_selection_screen.dart' as profile;

/// Onboarding wrapper for the comprehensive language selection screen
class LanguageSelectionScreen extends StatefulWidget {
  final Function(String) onLanguageSelected;

  const LanguageSelectionScreen({
    Key? key,
    required this.onLanguageSelected,
  }) : super(key: key);

  @override
  State<LanguageSelectionScreen> createState() =>
      _LanguageSelectionScreenState();
}

class _LanguageSelectionScreenState extends State<LanguageSelectionScreen> {
  @override
  Widget build(BuildContext context) {
    // Use our comprehensive language selection screen with all 88 languages
    // Features: Search, filters, dialect grouping, alternative names
    return profile.LanguageSelectionScreen(
      onLanguageSelected: (Language language) {
        // Pass the language code back to the onboarding flow
        widget.onLanguageSelected(language.code);
        // Close the selection screen and move to next step
        if (mounted) {
          // The callback will trigger _nextPage in onboarding_flow
        }
      },
    );
  }
}

// Legacy code removed - now using comprehensive language selector
// The old code had:
// - Manual API calls
// - Simple search
// - No dialect support
// - No alternative names (Teochew, Shanghainese, etc.)
//
// New features:
// - 88 languages with full metadata
// - Chinese subdialects (Teochew, Wu, Min Nan, Hakka, Xiang, Gan)
// - Search by alternative names (Teochew/Chaozhou, Shanghainese/Wu, etc.)
// - Filters: region, support level, tonal languages
// - Dialect grouping with expandable tiles
// - Support badges and speaker statistics
// - 4 tabs: Recommended, All Languages, Tonal, Popular

class _OldCodeRemovedPlaceholder extends StatelessWidget {
  // This is just a placeholder to maintain the file structure
  // The actual old code has been replaced with our new comprehensive system

  const _OldCodeRemovedPlaceholder();

  @override
  Widget build(BuildContext context) {
    return const SizedBox.shrink();
  }
}
