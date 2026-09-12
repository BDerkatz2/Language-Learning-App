import 'package:flutter/material.dart';
import '../models/native_speaker_audio.dart';
import '../services/native_speaker_library_service.dart';
import 'audio_recording_detail_screen.dart';

class NativeSpeakerLibraryScreen extends StatefulWidget {
  final String language;

  const NativeSpeakerLibraryScreen({
    super.key,
    this.language = 'mandarin',
  });

  @override
  State<NativeSpeakerLibraryScreen> createState() =>
      _NativeSpeakerLibraryScreenState();
}

class _NativeSpeakerLibraryScreenState extends State<NativeSpeakerLibraryScreen>
    with SingleTickerProviderStateMixin {
  final NativeSpeakerLibraryService _libraryService =
      NativeSpeakerLibraryService(baseUrl: 'http://10.0.2.2:8000');

  late TabController _tabController;
  List<AudioRecording> _recordings = [];
  List<NativeSpeaker> _speakers = [];
  List<AudioCollection> _collections = [];
  bool _isLoading = true;
  String? _error;

  AudioLibraryFilter _filter = AudioLibraryFilter();

  @override
  void initState() {
    super.initState();
    _tabController = TabController(length: 3, vsync: this);
    _initialize();
  }

  @override
  void dispose() {
    _tabController.dispose();
    _libraryService.dispose();
    super.dispose();
  }

  Future<void> _initialize() async {
    await _libraryService.initialize();
    await _loadData();
  }

  Future<void> _loadData() async {
    setState(() {
      _isLoading = true;
      _error = null;
    });

    try {
      final results = await Future.wait([
        _libraryService.searchRecordings(
          filter: _filter.copyWith(language: widget.language),
        ),
        _libraryService.getSpeakers(language: widget.language),
        _libraryService.getFeaturedCollections(language: widget.language),
      ]);

      setState(() {
        _recordings = results[0] as List<AudioRecording>;
        _speakers = results[1] as List<NativeSpeaker>;
        _collections = results[2] as List<AudioCollection>;
        _isLoading = false;
      });
    } catch (e) {
      setState(() {
        _error = e.toString();
        _isLoading = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Native Speaker Library'),
        actions: [
          IconButton(
            icon: const Icon(Icons.filter_list),
            onPressed: _showFilterDialog,
          ),
          IconButton(
            icon: const Icon(Icons.search),
            onPressed: _showSearchDialog,
          ),
        ],
        bottom: TabBar(
          controller: _tabController,
          tabs: const [
            Tab(text: 'Recordings', icon: Icon(Icons.audiotrack)),
            Tab(text: 'Speakers', icon: Icon(Icons.person)),
            Tab(text: 'Collections', icon: Icon(Icons.collections)),
          ],
        ),
      ),
      body: _buildBody(),
    );
  }

  Widget _buildBody() {
    if (_isLoading) {
      return const Center(child: CircularProgressIndicator());
    }

    if (_error != null) {
      return Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const Icon(Icons.error_outline, size: 64, color: Colors.red),
            const SizedBox(height: 16),
            Text(_error!),
            const SizedBox(height: 16),
            ElevatedButton(
              onPressed: _loadData,
              child: const Text('Retry'),
            ),
          ],
        ),
      );
    }

    return TabBarView(
      controller: _tabController,
      children: [
        _buildRecordingsList(),
        _buildSpeakersList(),
        _buildCollectionsList(),
      ],
    );
  }

  Widget _buildRecordingsList() {
    if (_recordings.isEmpty) {
      return const Center(
        child: Text('No recordings found'),
      );
    }

    return RefreshIndicator(
      onRefresh: _loadData,
      child: ListView.builder(
        padding: const EdgeInsets.all(8),
        itemCount: _recordings.length,
        itemBuilder: (context, index) {
          final recording = _recordings[index];
          return _buildRecordingCard(recording);
        },
      ),
    );
  }

  Widget _buildRecordingCard(AudioRecording recording) {
    return Card(
      margin: const EdgeInsets.symmetric(vertical: 4, horizontal: 8),
      child: ListTile(
        leading: CircleAvatar(
          backgroundColor: Colors.blue,
          child: const Icon(Icons.audiotrack, color: Colors.white),
        ),
        title: Text(
          recording.text,
          style: const TextStyle(fontWeight: FontWeight.bold),
        ),
        subtitle: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            if (recording.translation != null) Text(recording.translation!),
            const SizedBox(height: 4),
            Row(
              children: [
                Icon(Icons.timer, size: 14, color: Colors.grey[600]),
                const SizedBox(width: 4),
                Text(recording.durationFormatted),
                const SizedBox(width: 16),
                if (recording.tone != null) ...[
                  Icon(Icons.music_note, size: 14, color: Colors.grey[600]),
                  const SizedBox(width: 4),
                  Text(recording.tone!),
                ],
                if (recording.isPremium) ...[
                  const SizedBox(width: 8),
                  const Icon(Icons.star, size: 14, color: Colors.amber),
                ],
              ],
            ),
          ],
        ),
        trailing: IconButton(
          icon: const Icon(Icons.play_arrow),
          onPressed: () => _playRecording(recording),
        ),
        onTap: () => _openRecordingDetail(recording),
      ),
    );
  }

  Widget _buildSpeakersList() {
    if (_speakers.isEmpty) {
      return const Center(
        child: Text('No speakers found'),
      );
    }

    return RefreshIndicator(
      onRefresh: _loadData,
      child: ListView.builder(
        padding: const EdgeInsets.all(8),
        itemCount: _speakers.length,
        itemBuilder: (context, index) {
          final speaker = _speakers[index];
          return _buildSpeakerCard(speaker);
        },
      ),
    );
  }

  Widget _buildSpeakerCard(NativeSpeaker speaker) {
    return Card(
      margin: const EdgeInsets.symmetric(vertical: 4, horizontal: 8),
      child: ListTile(
        leading: CircleAvatar(
          backgroundImage: speaker.avatarUrl != null
              ? NetworkImage(speaker.avatarUrl!)
              : null,
          child: speaker.avatarUrl == null
              ? Text(speaker.name[0].toUpperCase())
              : null,
        ),
        title: Row(
          children: [
            Text(
              speaker.name,
              style: const TextStyle(fontWeight: FontWeight.bold),
            ),
            if (speaker.isVerified) ...[
              const SizedBox(width: 4),
              const Icon(Icons.verified, size: 16, color: Colors.blue),
            ],
          ],
        ),
        subtitle: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text('${speaker.dialect} • ${speaker.gender.name}'),
            const SizedBox(height: 4),
            Row(
              children: [
                const Icon(Icons.audiotrack, size: 14),
                const SizedBox(width: 4),
                Text('${speaker.recordingCount} recordings'),
                const SizedBox(width: 16),
                const Icon(Icons.star, size: 14, color: Colors.amber),
                const SizedBox(width: 4),
                Text(speaker.rating.toStringAsFixed(1)),
              ],
            ),
          ],
        ),
        onTap: () => _openSpeakerDetail(speaker),
      ),
    );
  }

  Widget _buildCollectionsList() {
    if (_collections.isEmpty) {
      return const Center(
        child: Text('No collections found'),
      );
    }

    return RefreshIndicator(
      onRefresh: _loadData,
      child: ListView.builder(
        padding: const EdgeInsets.all(8),
        itemCount: _collections.length,
        itemBuilder: (context, index) {
          final collection = _collections[index];
          return _buildCollectionCard(collection);
        },
      ),
    );
  }

  Widget _buildCollectionCard(AudioCollection collection) {
    return Card(
      margin: const EdgeInsets.symmetric(vertical: 4, horizontal: 8),
      clipBehavior: Clip.antiAlias,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          if (collection.coverImageUrl != null)
            Image.network(
              collection.coverImageUrl!,
              height: 150,
              width: double.infinity,
              fit: BoxFit.cover,
            ),
          ListTile(
            title: Text(
              collection.name,
              style: const TextStyle(fontWeight: FontWeight.bold),
            ),
            subtitle: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(collection.description),
                const SizedBox(height: 4),
                Row(
                  children: [
                    const Icon(Icons.audiotrack, size: 14),
                    const SizedBox(width: 4),
                    Text('${collection.recordingCount} recordings'),
                    if (collection.isFeatured) ...[
                      const SizedBox(width: 8),
                      const Icon(Icons.star, size: 14, color: Colors.amber),
                      const Text(' Featured'),
                    ],
                  ],
                ),
              ],
            ),
            trailing: const Icon(Icons.arrow_forward_ios),
            onTap: () => _openCollectionDetail(collection),
          ),
        ],
      ),
    );
  }

  Future<void> _playRecording(AudioRecording recording) async {
    try {
      await _libraryService.playRecording(recording);

      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text('Playing: ${recording.text}'),
          action: SnackBarAction(
            label: 'Stop',
            onPressed: () => _libraryService.stop(),
          ),
        ),
      );
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Failed to play: $e')),
      );
    }
  }

  void _openRecordingDetail(AudioRecording recording) {
    Navigator.push(
      context,
      MaterialPageRoute(
        builder: (context) => AudioRecordingDetailScreen(
          recording: recording,
          libraryService: _libraryService,
        ),
      ),
    );
  }

  void _openSpeakerDetail(NativeSpeaker speaker) {
    // TODO: Implement speaker detail screen
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text('Opening ${speaker.name} profile...')),
    );
  }

  void _openCollectionDetail(AudioCollection collection) {
    // TODO: Implement collection detail screen
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text('Opening ${collection.name}...')),
    );
  }

  void _showFilterDialog() {
    // TODO: Implement filter dialog
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(content: Text('Filter dialog coming soon')),
    );
  }

  void _showSearchDialog() {
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Search'),
        content: TextField(
          autofocus: true,
          decoration: const InputDecoration(
            hintText: 'Enter search term...',
            prefixIcon: Icon(Icons.search),
          ),
          onSubmitted: (value) {
            Navigator.pop(context);
            setState(() {
              _filter = _filter.copyWith(searchQuery: value);
            });
            _loadData();
          },
        ),
      ),
    );
  }
}

// Extension to add copyWith to AudioLibraryFilter
extension AudioLibraryFilterExtension on AudioLibraryFilter {
  AudioLibraryFilter copyWith({
    String? language,
    String? searchQuery,
  }) {
    return AudioLibraryFilter(
      language: language ?? this.language,
      tone: tone,
      tags: tags,
      gender: gender,
      age: age,
      minQuality: minQuality,
      premiumOnly: premiumOnly,
      searchQuery: searchQuery ?? this.searchQuery,
      limit: limit,
      offset: offset,
    );
  }
}
