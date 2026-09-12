import 'package:flutter/material.dart';
import '../models/language.dart';
import '../services/language_library_service.dart';

class LanguageSelectionScreen extends StatefulWidget {
  final Function(Language) onLanguageSelected;
  final String? currentLanguageCode;

  const LanguageSelectionScreen({
    Key? key,
    required this.onLanguageSelected,
    this.currentLanguageCode,
  }) : super(key: key);

  @override
  State<LanguageSelectionScreen> createState() =>
      _LanguageSelectionScreenState();
}

class _LanguageSelectionScreenState extends State<LanguageSelectionScreen>
    with SingleTickerProviderStateMixin {
  late TabController _tabController;
  final TextEditingController _searchController = TextEditingController();

  List<Language> _displayedLanguages = [];
  String? _selectedRegion;
  String? _selectedSupport;
  bool _showTonalOnly = false;
  bool _showDialects = true;
  String _searchQuery = '';

  @override
  void initState() {
    super.initState();
    _tabController = TabController(length: 4, vsync: this);
    _loadLanguages();
  }

  @override
  void dispose() {
    _tabController.dispose();
    _searchController.dispose();
    super.dispose();
  }

  void _loadLanguages() {
    setState(() {
      switch (_tabController.index) {
        case 0: // Recommended
          _displayedLanguages =
              LanguageLibraryService.getRecommendedLanguages();
          break;
        case 1: // All Languages
          _displayedLanguages = _showDialects
              ? LanguageLibraryService.getAllLanguages()
              : LanguageLibraryService.getMainLanguages();
          // Sort alphabetically by name
          _displayedLanguages.sort((a, b) => a.name.compareTo(b.name));
          break;
        case 2: // Tonal Languages
          _displayedLanguages = LanguageLibraryService.getTonalLanguages();
          break;
        case 3: // Popular
          _displayedLanguages = LanguageLibraryService.getPopularLanguages();
          break;
      }
      _applyFilters();
    });
  }

  void _applyFilters() {
    var filtered = List<Language>.from(_displayedLanguages);

    // Apply search
    if (_searchQuery.isNotEmpty) {
      filtered = LanguageLibraryService.searchLanguages(_searchQuery);
    }

    // Apply region filter
    if (_selectedRegion != null) {
      filtered =
          filtered.where((lang) => lang.region == _selectedRegion).toList();
    }

    // Apply support level filter
    if (_selectedSupport != null) {
      filtered = filtered
          .where((lang) => lang.supportLevel == _selectedSupport)
          .toList();
    }

    // Apply tonal filter
    if (_showTonalOnly) {
      filtered =
          filtered.where((lang) => lang.isTonal || lang.isPitchAccent).toList();
    }

    setState(() {
      _displayedLanguages = filtered;
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Choose Your Language'),
        bottom: PreferredSize(
          preferredSize: const Size.fromHeight(120),
          child: Column(
            children: [
              // Search bar
              Padding(
                padding:
                    const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                child: TextField(
                  controller: _searchController,
                  decoration: InputDecoration(
                    hintText: 'Search languages...',
                    prefixIcon: const Icon(Icons.search),
                    suffixIcon: _searchQuery.isNotEmpty
                        ? IconButton(
                            icon: const Icon(Icons.clear),
                            onPressed: () {
                              _searchController.clear();
                              setState(() {
                                _searchQuery = '';
                                _applyFilters();
                              });
                            },
                          )
                        : IconButton(
                            icon: const Icon(Icons.filter_list),
                            onPressed: _showFilterSheet,
                          ),
                    border: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(12),
                    ),
                    filled: true,
                    fillColor: Colors.grey[100],
                  ),
                  onChanged: (value) {
                    setState(() {
                      _searchQuery = value;
                      _applyFilters();
                    });
                  },
                ),
              ),
              // Tabs
              TabBar(
                controller: _tabController,
                onTap: (_) => _loadLanguages(),
                tabs: const [
                  Tab(text: '⭐ Recommended'),
                  Tab(text: '🌍 All'),
                  Tab(text: '🎵 Tonal'),
                  Tab(text: '📈 Popular'),
                ],
              ),
            ],
          ),
        ),
      ),
      body: Column(
        children: [
          // Active filters chip row
          if (_selectedRegion != null ||
              _selectedSupport != null ||
              _showTonalOnly)
            Container(
              height: 50,
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
              child: ListView(
                scrollDirection: Axis.horizontal,
                children: [
                  if (_selectedRegion != null)
                    _buildFilterChip(
                      'Region: $_selectedRegion',
                      () => setState(() {
                        _selectedRegion = null;
                        _applyFilters();
                      }),
                    ),
                  if (_selectedSupport != null)
                    _buildFilterChip(
                      'Support: $_selectedSupport',
                      () => setState(() {
                        _selectedSupport = null;
                        _applyFilters();
                      }),
                    ),
                  if (_showTonalOnly)
                    _buildFilterChip(
                      'Tonal Only',
                      () => setState(() {
                        _showTonalOnly = false;
                        _applyFilters();
                      }),
                    ),
                  TextButton.icon(
                    onPressed: () {
                      setState(() {
                        _selectedRegion = null;
                        _selectedSupport = null;
                        _showTonalOnly = false;
                        _applyFilters();
                      });
                    },
                    icon: const Icon(Icons.clear_all, size: 16),
                    label: const Text('Clear All'),
                  ),
                ],
              ),
            ),

          // Language list
          Expanded(
            child: _displayedLanguages.isEmpty
                ? Center(
                    child: Column(
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        const Icon(Icons.language,
                            size: 64, color: Colors.grey),
                        const SizedBox(height: 16),
                        Text(
                          'No languages found',
                          style: Theme.of(context).textTheme.titleLarge,
                        ),
                        const SizedBox(height: 8),
                        const Text('Try adjusting your filters'),
                      ],
                    ),
                  )
                : _buildLanguageList(),
          ),
        ],
      ),
      floatingActionButton: FloatingActionButton.extended(
        onPressed: _showFilterSheet,
        icon: const Icon(Icons.tune),
        label: const Text('Filters'),
      ),
    );
  }

  Widget _buildFilterChip(String label, VoidCallback onDelete) {
    return Padding(
      padding: const EdgeInsets.only(right: 8),
      child: Chip(
        label: Text(label),
        deleteIcon: const Icon(Icons.close, size: 16),
        onDeleted: onDelete,
      ),
    );
  }

  Widget _buildLanguageList() {
    // Group languages by parent if showing dialects
    if (_showDialects && _tabController.index == 1) {
      return _buildGroupedLanguageList();
    }

    return ListView.builder(
      itemCount: _displayedLanguages.length,
      itemBuilder: (context, index) {
        final language = _displayedLanguages[index];
        return _buildLanguageTile(language);
      },
    );
  }

  Widget _buildGroupedLanguageList() {
    final mainLanguages =
        _displayedLanguages.where((l) => l.parentLanguage == null).toList();

    return ListView.builder(
      itemCount: mainLanguages.length,
      itemBuilder: (context, index) {
        final mainLang = mainLanguages[index];
        final subdialects =
            LanguageLibraryService.getSubdialects(mainLang.name);

        if (subdialects.isEmpty || !mainLang.hasDialects) {
          return _buildLanguageTile(mainLang);
        }

        return ExpansionTile(
          leading: _buildLanguageIcon(mainLang),
          title: Text(
            mainLang.name,
            style: const TextStyle(fontWeight: FontWeight.bold),
          ),
          subtitle: Text(
            '${subdialects.length} dialects available • ${mainLang.supportBadge}',
            style: TextStyle(fontSize: 12, color: Colors.grey[600]),
          ),
          trailing: Text(
            '${mainLang.estimatedSpeakers}M speakers',
            style: TextStyle(fontSize: 12, color: Colors.grey[600]),
          ),
          children: [
            _buildLanguageTile(mainLang, isMainVariant: true),
            ...subdialects.map(
                (dialect) => _buildLanguageTile(dialect, isSubdialect: true)),
          ],
        );
      },
    );
  }

  Widget _buildLanguageTile(Language language,
      {bool isMainVariant = false, bool isSubdialect = false}) {
    final isSelected = language.code == widget.currentLanguageCode;

    return ListTile(
      leading: isSubdialect
          ? const SizedBox(
              width: 40, child: Icon(Icons.subdirectory_arrow_right, size: 20))
          : _buildLanguageIcon(language),
      title: Row(
        children: [
          Expanded(
            child: Text(
              language.displayName,
              style: TextStyle(
                fontWeight: isMainVariant ? FontWeight.bold : FontWeight.normal,
              ),
            ),
          ),
          if (isSelected)
            const Icon(Icons.check_circle, color: Colors.green, size: 20),
        ],
      ),
      subtitle: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            '${language.region} • ${language.supportBadge}',
            style: const TextStyle(fontSize: 12),
          ),
          if (language.isTonal || language.isPitchAccent)
            Text(
              language.isPitchAccent
                  ? '📈 Pitch Accent'
                  : '🎵 ${language.numberOfTones} tones',
              style: TextStyle(fontSize: 11, color: Colors.blue[700]),
            ),
          if (language.specialFeatures.isNotEmpty)
            Wrap(
              spacing: 4,
              children: language.specialFeatures.take(3).map((feature) {
                return Chip(
                  label: Text(
                    feature.replaceAll('_', ' '),
                    style: const TextStyle(fontSize: 10),
                  ),
                  padding: EdgeInsets.zero,
                  materialTapTargetSize: MaterialTapTargetSize.shrinkWrap,
                );
              }).toList(),
            ),
        ],
      ),
      trailing: !isSubdialect
          ? Column(
              mainAxisAlignment: MainAxisAlignment.center,
              crossAxisAlignment: CrossAxisAlignment.end,
              children: [
                Text(
                  '${language.estimatedSpeakers}M',
                  style: const TextStyle(fontWeight: FontWeight.bold),
                ),
                const Text(
                  'speakers',
                  style: TextStyle(fontSize: 10, color: Colors.grey),
                ),
              ],
            )
          : null,
      tileColor: isSelected ? Colors.green[50] : null,
      onTap: () {
        widget.onLanguageSelected(language);
      },
    );
  }

  Widget _buildLanguageIcon(Language language) {
    String emoji = '🌍';
    if (language.isTonal)
      emoji = '🎵';
    else if (language.isPitchAccent)
      emoji = '📈';
    else if (language.region == 'East Asia')
      emoji = '🇨🇳';
    else if (language.region == 'Europe')
      emoji = '🇪🇺';
    else if (language.region == 'Middle East')
      emoji = '🕌';
    else if (language.region == 'South Asia')
      emoji = '🇮🇳';
    else if (language.region == 'Africa')
      emoji = '🌍';
    else if (language.region == 'Americas') emoji = '🌎';

    return CircleAvatar(
      child: Text(emoji, style: const TextStyle(fontSize: 24)),
      backgroundColor: Colors.grey[200],
    );
  }

  void _showFilterSheet() {
    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(20)),
      ),
      builder: (context) => DraggableScrollableSheet(
        initialChildSize: 0.7,
        minChildSize: 0.5,
        maxChildSize: 0.9,
        expand: false,
        builder: (context, scrollController) {
          return _buildFilterContent(scrollController);
        },
      ),
    );
  }

  Widget _buildFilterContent(ScrollController scrollController) {
    return StatefulBuilder(
      builder: (context, setModalState) {
        return Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Handle bar
              Center(
                child: Container(
                  width: 40,
                  height: 4,
                  decoration: BoxDecoration(
                    color: Colors.grey[300],
                    borderRadius: BorderRadius.circular(2),
                  ),
                ),
              ),
              const SizedBox(height: 16),

              Text(
                'Filter Languages',
                style: Theme.of(context).textTheme.headlineSmall,
              ),
              const SizedBox(height: 16),

              Expanded(
                child: ListView(
                  controller: scrollController,
                  children: [
                    // Region filter
                    Text('Region',
                        style: Theme.of(context).textTheme.titleMedium),
                    Wrap(
                      spacing: 8,
                      children: [
                        FilterChip(
                          label: const Text('All Regions'),
                          selected: _selectedRegion == null,
                          onSelected: (selected) {
                            setModalState(() => _selectedRegion = null);
                            setState(() => _selectedRegion = null);
                          },
                        ),
                        ...LanguageLibraryService.getRegions().map((region) {
                          return FilterChip(
                            label: Text(region),
                            selected: _selectedRegion == region,
                            onSelected: (selected) {
                              setModalState(() =>
                                  _selectedRegion = selected ? region : null);
                              setState(() =>
                                  _selectedRegion = selected ? region : null);
                            },
                          );
                        }),
                      ],
                    ),
                    const Divider(height: 32),

                    // Support level filter
                    Text('Support Level',
                        style: Theme.of(context).textTheme.titleMedium),
                    Wrap(
                      spacing: 8,
                      children: [
                        FilterChip(
                          label: const Text('All Levels'),
                          selected: _selectedSupport == null,
                          onSelected: (selected) {
                            setModalState(() => _selectedSupport = null);
                            setState(() => _selectedSupport = null);
                          },
                        ),
                        FilterChip(
                          label: const Text('✅ Full Support'),
                          selected: _selectedSupport == 'FULL',
                          onSelected: (selected) {
                            setModalState(() =>
                                _selectedSupport = selected ? 'FULL' : null);
                            setState(() =>
                                _selectedSupport = selected ? 'FULL' : null);
                          },
                        ),
                        FilterChip(
                          label: const Text('⚠️ Partial'),
                          selected: _selectedSupport == 'PARTIAL',
                          onSelected: (selected) {
                            setModalState(() =>
                                _selectedSupport = selected ? 'PARTIAL' : null);
                            setState(() =>
                                _selectedSupport = selected ? 'PARTIAL' : null);
                          },
                        ),
                        FilterChip(
                          label: const Text('🧪 Experimental'),
                          selected: _selectedSupport == 'EXPERIMENTAL',
                          onSelected: (selected) {
                            setModalState(() => _selectedSupport =
                                selected ? 'EXPERIMENTAL' : null);
                            setState(() => _selectedSupport =
                                selected ? 'EXPERIMENTAL' : null);
                          },
                        ),
                      ],
                    ),
                    const Divider(height: 32),

                    // Tonal filter
                    SwitchListTile(
                      title: const Text('Show Tonal Languages Only'),
                      subtitle: const Text(
                          'Languages with tone or pitch accent systems'),
                      value: _showTonalOnly,
                      onChanged: (value) {
                        setModalState(() => _showTonalOnly = value);
                        setState(() => _showTonalOnly = value);
                      },
                    ),

                    // Dialect filter
                    SwitchListTile(
                      title: const Text('Show Dialects & Regional Variants'),
                      subtitle: const Text(
                          'Include subdialects like Cantonese, Mexican Spanish, etc.'),
                      value: _showDialects,
                      onChanged: (value) {
                        setModalState(() => _showDialects = value);
                        setState(() {
                          _showDialects = value;
                          _loadLanguages();
                        });
                      },
                    ),
                  ],
                ),
              ),

              // Apply button
              SizedBox(
                width: double.infinity,
                child: ElevatedButton(
                  onPressed: () {
                    _applyFilters();
                    Navigator.pop(context);
                  },
                  child: const Text('Apply Filters'),
                ),
              ),
            ],
          ),
        );
      },
    );
  }
}
