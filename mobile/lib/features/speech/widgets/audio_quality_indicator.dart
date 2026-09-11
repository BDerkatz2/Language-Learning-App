import 'package:flutter/material.dart';
import '../services/audio_optimization_service.dart';

class AudioQualityIndicator extends StatelessWidget {
  final AudioQualityReport report;
  final bool showDetails;

  const AudioQualityIndicator({
    Key? key,
    required this.report,
    this.showDetails = true,
  }) : super(key: key);

  @override
  Widget build(BuildContext context) {
    return Card(
      elevation: 2,
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            _buildQualityHeader(),
            if (showDetails) ...[
              const SizedBox(height: 16),
              _buildMetrics(),
            ],
            if (report.issues.isNotEmpty) ...[
              const SizedBox(height: 16),
              _buildIssues(),
            ],
            if (report.warnings.isNotEmpty) ...[
              const SizedBox(height: 12),
              _buildWarnings(),
            ],
          ],
        ),
      ),
    );
  }

  Widget _buildQualityHeader() {
    final color = _getQualityColor();
    final icon = _getQualityIcon();

    return Row(
      children: [
        Icon(icon, color: color, size: 32),
        const SizedBox(width: 12),
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                'Audio Quality: ${report.getQualityLevel()}',
                style: TextStyle(
                  fontSize: 18,
                  fontWeight: FontWeight.bold,
                  color: color,
                ),
              ),
              const SizedBox(height: 4),
              LinearProgressIndicator(
                value: report.overallQuality / 100,
                backgroundColor: Colors.grey[300],
                color: color,
              ),
            ],
          ),
        ),
        Text(
          '${report.overallQuality.toStringAsFixed(0)}%',
          style: TextStyle(
            fontSize: 20,
            fontWeight: FontWeight.bold,
            color: color,
          ),
        ),
      ],
    );
  }

  Widget _buildMetrics() {
    return Column(
      children: [
        _buildMetricRow(
          'Volume',
          '${report.volumeDb.toStringAsFixed(1)} dB',
          _getVolumeStatus(),
          Icons.volume_up,
        ),
        const Divider(height: 16),
        _buildMetricRow(
          'Signal/Noise',
          '${report.signalToNoiseRatio.toStringAsFixed(1)} dB',
          _getSNRStatus(),
          Icons.graphic_eq,
        ),
        const Divider(height: 16),
        _buildMetricRow(
          'Clipping',
          '${(report.clippingRatio * 100).toStringAsFixed(2)}%',
          _getClippingStatus(),
          Icons.warning_amber,
        ),
        const Divider(height: 16),
        _buildMetricRow(
          'Dynamic Range',
          '${report.dynamicRange.toStringAsFixed(1)} dB',
          _getDynamicRangeStatus(),
          Icons.show_chart,
        ),
      ],
    );
  }

  Widget _buildMetricRow(
    String label,
    String value,
    String status,
    IconData icon,
  ) {
    return Row(
      children: [
        Icon(icon, size: 20, color: Colors.grey[600]),
        const SizedBox(width: 8),
        Expanded(
          child: Text(
            label,
            style: const TextStyle(fontSize: 14),
          ),
        ),
        Text(
          value,
          style: const TextStyle(
            fontSize: 14,
            fontWeight: FontWeight.bold,
          ),
        ),
        const SizedBox(width: 8),
        Container(
          padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
          decoration: BoxDecoration(
            color: _getStatusColor(status).withOpacity(0.2),
            borderRadius: BorderRadius.circular(4),
          ),
          child: Text(
            status,
            style: TextStyle(
              fontSize: 12,
              color: _getStatusColor(status),
              fontWeight: FontWeight.w500,
            ),
          ),
        ),
      ],
    );
  }

  Widget _buildIssues() {
    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: Colors.red[50],
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: Colors.red[200]!),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(Icons.error_outline, color: Colors.red[700], size: 20),
              const SizedBox(width: 8),
              Text(
                'Issues Found',
                style: TextStyle(
                  fontWeight: FontWeight.bold,
                  color: Colors.red[700],
                ),
              ),
            ],
          ),
          const SizedBox(height: 8),
          ...report.issues.map((issue) => Padding(
                padding: const EdgeInsets.only(left: 28, top: 4),
                child: Text(
                  '• $issue',
                  style: TextStyle(fontSize: 13, color: Colors.red[900]),
                ),
              )),
        ],
      ),
    );
  }

  Widget _buildWarnings() {
    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: Colors.orange[50],
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: Colors.orange[200]!),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(Icons.warning_amber, color: Colors.orange[700], size: 20),
              const SizedBox(width: 8),
              Text(
                'Warnings',
                style: TextStyle(
                  fontWeight: FontWeight.bold,
                  color: Colors.orange[700],
                ),
              ),
            ],
          ),
          const SizedBox(height: 8),
          ...report.warnings.map((warning) => Padding(
                padding: const EdgeInsets.only(left: 28, top: 4),
                child: Text(
                  '• $warning',
                  style: TextStyle(fontSize: 13, color: Colors.orange[900]),
                ),
              )),
        ],
      ),
    );
  }

  Color _getQualityColor() {
    if (report.overallQuality >= 90) return Colors.green;
    if (report.overallQuality >= 75) return Colors.lightGreen;
    if (report.overallQuality >= 60) return Colors.orange;
    if (report.overallQuality >= 40) return Colors.deepOrange;
    return Colors.red;
  }

  IconData _getQualityIcon() {
    if (report.overallQuality >= 90) return Icons.check_circle;
    if (report.overallQuality >= 75) return Icons.thumb_up;
    if (report.overallQuality >= 60) return Icons.info;
    if (report.overallQuality >= 40) return Icons.warning;
    return Icons.error;
  }

  String _getVolumeStatus() {
    if (report.volumeDb < -50) return 'Too Low';
    if (report.volumeDb < -40) return 'Low';
    if (report.volumeDb < -10) return 'Good';
    if (report.volumeDb < -3) return 'High';
    return 'Too High';
  }

  String _getSNRStatus() {
    if (report.signalToNoiseRatio >= 40) return 'Excellent';
    if (report.signalToNoiseRatio >= 30) return 'Good';
    if (report.signalToNoiseRatio >= 20) return 'Fair';
    if (report.signalToNoiseRatio >= 10) return 'Poor';
    return 'Very Poor';
  }

  String _getClippingStatus() {
    if (report.clippingRatio < 0.001) return 'None';
    if (report.clippingRatio < 0.01) return 'Minor';
    if (report.clippingRatio < 0.05) return 'Moderate';
    return 'Severe';
  }

  String _getDynamicRangeStatus() {
    if (report.dynamicRange >= 40) return 'Excellent';
    if (report.dynamicRange >= 30) return 'Good';
    if (report.dynamicRange >= 20) return 'Fair';
    return 'Poor';
  }

  Color _getStatusColor(String status) {
    switch (status.toLowerCase()) {
      case 'excellent':
      case 'good':
      case 'none':
        return Colors.green;
      case 'fair':
      case 'minor':
        return Colors.orange;
      case 'poor':
      case 'low':
      case 'moderate':
        return Colors.deepOrange;
      default:
        return Colors.red;
    }
  }
}
