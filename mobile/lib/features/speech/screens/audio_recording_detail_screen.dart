import 'package:flutter/material.dart';
import 'package:just_audio/just_audio.dart';
import '../models/native_speaker_audio.dart';
import '../services/native_speaker_library_service.dart';

class AudioRecordingDetailScreen extends StatefulWidget {
  final AudioRecording recording;
  final NativeSpeakerLibraryService libraryService;

  const AudioRecordingDetailScreen({
    super.key,
    required this.recording,
    required this.libraryService,
  });

  @override
  State<AudioRecordingDetailScreen> createState() =>
      _AudioRecordingDetailScreenState();
}

class _AudioRecordingDetailScreenState
    extends State<AudioRecordingDetailScreen> {
  bool _isPlaying = false;
  bool _isLoading = false;
  bool _isCached = false;
  Duration _position = Duration.zero;
  Duration _duration = Duration.zero;

  @override
  void initState() {
    super.initState();
    _checkCached();
    _setupAudioListeners();
  }

  Future<void> _checkCached() async {
    final cached = await widget.libraryService.isCached(widget.recording.id);
    setState(() => _isCached = cached);
  }

  void _setupAudioListeners() {
    widget.libraryService.positionStream.listen((position) {
      setState(() => _position = position);
    });

    widget.libraryService.playerStateStream.listen((state) {
      setState(() {
        _isPlaying = state.playing;
        _duration = state.processingState == ProcessingState.ready
            ? Duration(milliseconds: widget.recording.durationMs)
            : Duration.zero;
      });
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Recording Details'),
        actions: [
          if (_isCached)
            IconButton(
              icon: const Icon(Icons.download_done),
              onPressed: () {
                ScaffoldMessenger.of(context).showSnackBar(
                  const SnackBar(content: Text('Already downloaded')),
                );
              },
            )
          else
            IconButton(
              icon: const Icon(Icons.download),
              onPressed: _downloadRecording,
            ),
          IconButton(
            icon: const Icon(Icons.share),
            onPressed: _shareRecording,
          ),
        ],
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            _buildAudioPlayer(),
            const SizedBox(height: 24),
            _buildRecordingInfo(),
            const SizedBox(height: 24),
            _buildMetadata(),
            const SizedBox(height: 24),
            _buildTags(),
          ],
        ),
      ),
    );
  }

  Widget _buildAudioPlayer() {
    return Card(
      elevation: 4,
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          children: [
            Text(
              widget.recording.text,
              style: const TextStyle(
                fontSize: 32,
                fontWeight: FontWeight.bold,
              ),
              textAlign: TextAlign.center,
            ),
            if (widget.recording.translation != null) ...[
              const SizedBox(height: 8),
              Text(
                widget.recording.translation!,
                style: TextStyle(
                  fontSize: 18,
                  color: Colors.grey[600],
                ),
                textAlign: TextAlign.center,
              ),
            ],
            const SizedBox(height: 32),
            Slider(
              value: _position.inMilliseconds.toDouble(),
              max: _duration.inMilliseconds.toDouble() > 0
                  ? _duration.inMilliseconds.toDouble()
                  : widget.recording.durationMs.toDouble(),
              onChanged: (value) {
                // Seek to position
              },
            ),
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Text(_formatDuration(_position)),
                Text(_formatDuration(_duration)),
              ],
            ),
            const SizedBox(height: 16),
            Row(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                IconButton(
                  icon: const Icon(Icons.replay_10),
                  iconSize: 32,
                  onPressed: () {
                    // Seek back 10s
                  },
                ),
                const SizedBox(width: 24),
                Container(
                  width: 80,
                  height: 80,
                  decoration: BoxDecoration(
                    shape: BoxShape.circle,
                    color: Colors.blue,
                  ),
                  child: IconButton(
                    icon: Icon(
                      _isPlaying ? Icons.pause : Icons.play_arrow,
                      size: 48,
                    ),
                    color: Colors.white,
                    onPressed: _togglePlayback,
                  ),
                ),
                const SizedBox(width: 24),
                IconButton(
                  icon: const Icon(Icons.forward_10),
                  iconSize: 32,
                  onPressed: () {
                    // Seek forward 10s
                  },
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildRecordingInfo() {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text(
              'Recording Information',
              style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 16),
            _buildInfoRow(
                Icons.language, 'Language', widget.recording.language),
            if (widget.recording.tone != null)
              _buildInfoRow(Icons.music_note, 'Tone', widget.recording.tone!),
            _buildInfoRow(
                Icons.timer, 'Duration', widget.recording.durationFormatted),
            _buildInfoRow(Icons.download, 'Downloads',
                '${widget.recording.downloadCount}'),
            _buildInfoRow(Icons.star, 'Rating',
                '${widget.recording.rating.toStringAsFixed(1)}/5.0'),
          ],
        ),
      ),
    );
  }

  Widget _buildInfoRow(IconData icon, String label, String value) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 8),
      child: Row(
        children: [
          Icon(icon, size: 20, color: Colors.grey[600]),
          const SizedBox(width: 12),
          SizedBox(
            width: 100,
            child: Text(
              label,
              style: TextStyle(
                color: Colors.grey[600],
                fontWeight: FontWeight.w500,
              ),
            ),
          ),
          Expanded(
            child: Text(
              value,
              style: const TextStyle(fontWeight: FontWeight.w500),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildMetadata() {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text(
              'Technical Details',
              style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 16),
            _buildInfoRow(
                Icons.high_quality, 'Quality', widget.recording.quality.name),
            _buildInfoRow(Icons.audiotrack, 'Sample Rate',
                '${widget.recording.sampleRate} Hz'),
            _buildInfoRow(Icons.insert_drive_file, 'Format',
                widget.recording.format.toUpperCase()),
            if (widget.recording.isPremium)
              _buildInfoRow(Icons.star, 'Premium', 'Yes'),
          ],
        ),
      ),
    );
  }

  Widget _buildTags() {
    if (widget.recording.tags.isEmpty) return const SizedBox.shrink();

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text(
          'Tags',
          style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
        ),
        const SizedBox(height: 12),
        Wrap(
          spacing: 8,
          runSpacing: 8,
          children: widget.recording.tags.map((tag) {
            return Chip(
              label: Text(tag),
              backgroundColor: Colors.blue[100],
            );
          }).toList(),
        ),
      ],
    );
  }

  Future<void> _togglePlayback() async {
    try {
      if (_isPlaying) {
        await widget.libraryService.pause();
      } else {
        await widget.libraryService.playRecording(widget.recording);
      }
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Playback error: $e')),
      );
    }
  }

  Future<void> _downloadRecording() async {
    setState(() => _isLoading = true);

    try {
      await widget.libraryService.downloadRecording(
        widget.recording,
        onProgress: (received, total) {
          // TODO: Show progress
        },
      );

      setState(() {
        _isCached = true;
        _isLoading = false;
      });

      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Downloaded successfully'),
          backgroundColor: Colors.green,
        ),
      );
    } catch (e) {
      setState(() => _isLoading = false);
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Download failed: $e')),
      );
    }
  }

  void _shareRecording() {
    // TODO: Implement sharing
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(content: Text('Share feature coming soon')),
    );
  }

  String _formatDuration(Duration duration) {
    final minutes = duration.inMinutes;
    final seconds = duration.inSeconds % 60;
    return '${minutes.toString().padLeft(2, '0')}:${seconds.toString().padLeft(2, '0')}';
  }
}
