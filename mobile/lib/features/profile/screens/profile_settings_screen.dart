import 'package:flutter/material.dart';
import '../models/language.dart';
import '../screens/language_selection_screen.dart';

/// Example usage of the Language Selection Screen
class ProfileSettingsScreen extends StatefulWidget {
  const ProfileSettingsScreen({Key? key}) : super(key: key);

  @override
  State<ProfileSettingsScreen> createState() => _ProfileSettingsScreenState();
}

class _ProfileSettingsScreenState extends State<ProfileSettingsScreen> {
  Language? _selectedLanguage;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Profile Settings'),
      ),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          ListTile(
            leading: const Icon(Icons.language),
            title: const Text('Learning Language'),
            subtitle: Text(
              _selectedLanguage?.displayName ?? 'Not selected',
              style: TextStyle(
                color: _selectedLanguage != null ? Colors.blue : Colors.grey,
              ),
            ),
            trailing: const Icon(Icons.chevron_right),
            onTap: () {
              Navigator.push(
                context,
                MaterialPageRoute(
                  builder: (context) => LanguageSelectionScreen(
                    currentLanguageCode: _selectedLanguage?.code,
                    onLanguageSelected: (language) {
                      setState(() {
                        _selectedLanguage = language;
                      });

                      // Show confirmation
                      ScaffoldMessenger.of(context).showSnackBar(
                        SnackBar(
                          content: Text('Selected ${language.displayName}'),
                          duration: const Duration(seconds: 2),
                        ),
                      );

                      // TODO: Save to backend/preferences
                      // await _saveLanguagePreference(language);
                    },
                  ),
                ),
              );
            },
          ),
          if (_selectedLanguage != null) ...[
            const Divider(),
            Padding(
              padding: const EdgeInsets.all(16),
              child: Card(
                child: Padding(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        'Language Details',
                        style: Theme.of(context).textTheme.titleMedium,
                      ),
                      const SizedBox(height: 12),
                      _buildDetailRow('Name', _selectedLanguage!.displayName),
                      _buildDetailRow('Region', _selectedLanguage!.region),
                      _buildDetailRow(
                          'Support', _selectedLanguage!.supportBadge),
                      _buildDetailRow(
                          'Writing System', _selectedLanguage!.writingSystem),
                      _buildDetailRow('Speakers',
                          '${_selectedLanguage!.estimatedSpeakers}M'),
                      if (_selectedLanguage!.isTonal ||
                          _selectedLanguage!.isPitchAccent)
                        _buildDetailRow(
                          'Tone System',
                          _selectedLanguage!.isPitchAccent
                              ? 'Pitch Accent'
                              : '${_selectedLanguage!.numberOfTones} tones',
                        ),
                      if (_selectedLanguage!.specialFeatures.isNotEmpty) ...[
                        const SizedBox(height: 8),
                        Text(
                          'Special Features:',
                          style: Theme.of(context).textTheme.labelSmall,
                        ),
                        const SizedBox(height: 4),
                        Wrap(
                          spacing: 4,
                          children:
                              _selectedLanguage!.specialFeatures.map((feature) {
                            return Chip(
                              label: Text(
                                feature.replaceAll('_', ' '),
                                style: const TextStyle(fontSize: 10),
                              ),
                              padding: EdgeInsets.zero,
                            );
                          }).toList(),
                        ),
                      ],
                    ],
                  ),
                ),
              ),
            ),
          ],
        ],
      ),
    );
  }

  Widget _buildDetailRow(String label, String value) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 4),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          SizedBox(
            width: 120,
            child: Text(
              '$label:',
              style: const TextStyle(fontWeight: FontWeight.bold),
            ),
          ),
          Expanded(
            child: Text(value),
          ),
        ],
      ),
    );
  }
}
