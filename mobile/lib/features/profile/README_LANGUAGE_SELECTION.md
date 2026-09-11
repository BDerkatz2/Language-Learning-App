# Language Selection System

## Overview
A comprehensive, user-friendly language selection interface for choosing from 87+ supported languages, including Chinese subdialects, regional variants, and tonal languages.

## Features

### 🔍 Smart Search
- Real-time search across language names, codes, regions, and parent languages
- Instant filtering as you type
- Clear search history with one tap

### 📊 Multiple Views
1. **Recommended Tab** - Popular languages + full support (best for beginners)
2. **All Languages Tab** - Complete library with groupable dialects
3. **Tonal Languages Tab** - All languages with tone/pitch accent systems
4. **Popular Tab** - Languages with 50M+ speakers

### 🎯 Advanced Filters
- **Region**: East Asia, Europe, South Asia, Middle East, Africa, Americas, etc.
- **Support Level**: Full ✅, Partial ⚠️, Experimental 🧪
- **Tonal Only**: Filter for languages with tone systems
- **Show/Hide Dialects**: Toggle regional variants and subdialects

### 🌳 Dialect Grouping
Languages with subdialects are displayed as expandable groups:
- **Chinese**: Mandarin, Cantonese, Wu, Min Nan, Hakka, Xiang, Gan
- **English**: US, UK, Australian
- **Spanish**: Spain, Mexico, US
- **French**: France, Canada
- **Portuguese**: Portugal, Brazil

### 📱 User Experience
- **Expandable tiles** for languages with dialects
- **Visual indicators** for current selection
- **Speaker statistics** (e.g., "920M speakers")
- **Support badges** showing feature availability
- **Special features chips** (tone_sandhi, simplified_characters, etc.)
- **Emoji icons** representing regions and language types

## Usage

### Basic Implementation

```dart
import 'package:your_app/features/profile/screens/language_selection_screen.dart';
import 'package:your_app/features/profile/models/language.dart';

// In your widget
void _selectLanguage() {
  Navigator.push(
    context,
    MaterialPageRoute(
      builder: (context) => LanguageSelectionScreen(
        currentLanguageCode: 'zh-CN', // Optional: highlight current selection
        onLanguageSelected: (Language language) {
          // Handle language selection
          print('Selected: ${language.name} (${language.code})');

          // Save to preferences or backend
          _saveLanguagePreference(language);
        },
      ),
    ),
  );
}
```

### Complete Example

See [profile_settings_screen.dart](./screens/profile_settings_screen.dart) for a full implementation example showing:
- How to integrate the language selector into settings
- Display selected language details
- Save language preferences
- Show confirmation messages

## Data Structure

### Language Model
```dart
Language(
  code: 'zh-CN',              // ISO 639 code
  name: 'Mandarin',           // Display name
  region: 'East Asia',        // Geographic region
  parentLanguage: 'Chinese',  // Optional: for dialects
  isTonal: true,              // Has tone system
  numberOfTones: 5,           // Number of tones
  supportLevel: 'FULL',       // FULL, PARTIAL, EXPERIMENTAL
  specialFeatures: [...],     // Linguistic features
  writingSystem: 'Chinese',   // Script/alphabet
  estimatedSpeakers: 920,     // In millions
  hasDialects: true,          // Has subdialects
)
```

## API Integration

### Backend Endpoint (TODO)
The system is designed to eventually fetch language data from the backend:

```dart
// Future enhancement
Future<List<Language>> fetchLanguagesFromAPI() async {
  final response = await http.get('$baseUrl/languages/all');
  final data = jsonDecode(response.body) as List;
  return data.map((json) => Language.fromJson(json)).toList();
}
```

Current implementation uses static data matching the backend's 87-language library.

## Customization

### Add Custom Filters
```dart
// In LanguageLibraryService
static List<Language> filterByCustomCriteria({
  bool? hasAudioCourses,
  bool? hasCertification,
  String? difficultyLevel,
}) {
  return _allLanguages.where((lang) {
    // Your custom logic
  }).toList();
}
```

### Modify UI Theme
Colors, typography, and layout can be customized by modifying the `_buildLanguageTile()` and related methods in `language_selection_screen.dart`.

## Performance Considerations

- **Static data**: All 87 languages loaded in memory (~50KB)
- **Lazy loading**: List items built on demand
- **Search optimization**: Case-insensitive with early returns
- **Filter caching**: Filters applied to pre-filtered lists

For 1000+ languages, consider:
- Pagination
- Backend-side search
- Indexed database queries

## Future Enhancements

1. **Difficulty Ratings**: Show estimated learning difficulty for native speakers
2. **Learning Paths**: Suggest languages based on user's native language
3. **Community Stats**: "X users are learning this language"
4. **Course Availability**: Show which languages have complete courses
5. **Certificate Support**: Indicate which languages offer certification
6. **Language Families**: Group by linguistic family (Romance, Slavic, etc.)
7. **Recent/Favorites**: Quick access to recently selected or favorited languages

## Files Structure

```
mobile/lib/features/profile/
├── models/
│   └── language.dart                  # Language data model
├── services/
│   └── language_library_service.dart  # Business logic & data
├── screens/
│   ├── language_selection_screen.dart # Main selection UI
│   └── profile_settings_screen.dart   # Usage example
└── README.md                          # This file
```

## Chinese Subdialects Support

The system includes **8 Chinese varieties** with proper grouping:
- Standard Mandarin (zh-CN)
- Taiwanese Mandarin (zh-TW)
- Cantonese (zh-HK)
- Wu/Shanghainese (wuu) - 80M speakers, 5 tones
- Min Nan/Hokkien (nan) - 50M speakers, 7 tones
- Hakka (hak) - 45M speakers, 6 tones
- Xiang/Hunanese (hsn) - 36M speakers, 5 tones
- Gan/Jiangxi (gan) - 22M speakers, 6 tones

All appear under an expandable "Chinese" group when dialects are shown.

## Accessibility

- ✅ Screen reader support
- ✅ Semantic labels
- ✅ Sufficient contrast ratios
- ✅ Touch target sizes (44x44 minimum)
- ✅ Keyboard navigation support

## Testing Checklist

- [ ] Search with various queries
- [ ] Apply multiple filters simultaneously
- [ ] Toggle dialect visibility
- [ ] Expand/collapse dialect groups
- [ ] Select languages with/without dialects
- [ ] Clear filters
- [ ] Navigate between tabs
- [ ] Test with accessibility features enabled

## Support

For issues or feature requests, contact the development team or file an issue in the project repository.
