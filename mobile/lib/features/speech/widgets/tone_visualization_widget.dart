/// Real-time tone visualization widget for pronunciation practice
///
/// Displays pitch contour with target overlay and color-coded feedback
library;

import 'package:flutter/material.dart';
import 'dart:math' as math;

class ToneVisualizationWidget extends StatefulWidget {
  final String status; // excellent, good, okay, off, listening
  final Color? statusColor;
  final double? currentPitch;
  final double? targetPitch;
  final List<double> pitchHistory;
  final List<double>? targetContour;
  final List<int>? tonePattern;
  final bool isRecording;
  final double height;

  const ToneVisualizationWidget({
    Key? key,
    required this.status,
    this.statusColor,
    this.currentPitch,
    this.targetPitch,
    this.pitchHistory = const [],
    this.targetContour,
    this.tonePattern,
    this.isRecording = false,
    this.height = 200.0,
  }) : super(key: key);

  @override
  State<ToneVisualizationWidget> createState() =>
      _ToneVisualizationWidgetState();
}

class _ToneVisualizationWidgetState extends State<ToneVisualizationWidget>
    with SingleTickerProviderStateMixin {
  late AnimationController _animationController;

  @override
  void initState() {
    super.initState();
    _animationController = AnimationController(
      duration: const Duration(milliseconds: 300),
      vsync: this,
    )..repeat(reverse: true);
  }

  @override
  void dispose() {
    _animationController.dispose();
    super.dispose();
  }

  Color _getStatusColor() {
    if (widget.statusColor != null) return widget.statusColor!;

    switch (widget.status) {
      case 'excellent':
        return Colors.green;
      case 'good':
        return Colors.lightGreen;
      case 'okay':
        return Colors.yellow;
      case 'off':
        return Colors.red.shade400;
      case 'listening':
        return Colors.grey;
      default:
        return Colors.blue;
    }
  }

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        // Main visualization
        Container(
          height: widget.height,
          decoration: BoxDecoration(
            color: Colors.grey.shade100,
            borderRadius: BorderRadius.circular(12),
            border: Border.all(color: Colors.grey.shade300),
          ),
          child: Stack(
            children: [
              // Grid lines
              CustomPaint(
                size: Size(double.infinity, widget.height),
                painter: GridPainter(),
              ),

              // Target contour (if available)
              if (widget.targetContour != null)
                CustomPaint(
                  size: Size(double.infinity, widget.height),
                  painter: ToneContourPainter(
                    pitchData: widget.targetContour!,
                    color: Colors.blue.shade300.withOpacity(0.5),
                    strokeWidth: 3.0,
                    isDashed: true,
                  ),
                ),

              // User pitch contour
              if (widget.pitchHistory.isNotEmpty)
                CustomPaint(
                  size: Size(double.infinity, widget.height),
                  painter: ToneContourPainter(
                    pitchData: widget.pitchHistory,
                    color: _getStatusColor(),
                    strokeWidth: 4.0,
                    isDashed: false,
                  ),
                ),

              // Realtime indicator (animated pulse)
              if (widget.isRecording)
                Positioned(
                  right: 20,
                  top: 20,
                  child: AnimatedBuilder(
                    animation: _animationController,
                    builder: (context, child) {
                      return Container(
                        width: 12 + (_animationController.value * 8),
                        height: 12 + (_animationController.value * 8),
                        decoration: BoxDecoration(
                          color: Colors.red.withOpacity(
                              0.8 - (_animationController.value * 0.3)),
                          shape: BoxShape.circle,
                        ),
                      );
                    },
                  ),
                ),

              // Status indicator
              Positioned(
                left: 12,
                top: 12,
                child: Container(
                  padding:
                      const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                  decoration: BoxDecoration(
                    color: _getStatusColor().withOpacity(0.9),
                    borderRadius: BorderRadius.circular(16),
                  ),
                  child: Text(
                    widget.status.toUpperCase(),
                    style: const TextStyle(
                      color: Colors.white,
                      fontSize: 12,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                ),
              ),
            ],
          ),
        ),

        const SizedBox(height: 16),

        // Pitch indicator
        if (widget.currentPitch != null || widget.targetPitch != null)
          PitchIndicator(
            currentPitch: widget.currentPitch ?? 0.0,
            targetPitch: widget.targetPitch ?? 0.0,
            status: widget.status,
          ),

        // Tone pattern display
        if (widget.tonePattern != null)
          Padding(
            padding: const EdgeInsets.only(top: 16),
            child: TonePatternDisplay(
              chaoPattern: widget.tonePattern!,
              toneName: 'Target Tone',
              description: 'Match this tone pattern',
            ),
          ),
      ],
    );
  }
}

/// Painter for tone contour line
class ToneContourPainter extends CustomPainter {
  final List<double> pitchData;
  final Color color;
  final double strokeWidth;
  final bool isDashed;

  ToneContourPainter({
    required this.pitchData,
    required this.color,
    required this.strokeWidth,
    required this.isDashed,
  });

  @override
  void paint(Canvas canvas, Size size) {
    if (pitchData.isEmpty) return;

    final paint = Paint()
      ..color = color
      ..strokeWidth = strokeWidth
      ..style = PaintingStyle.stroke
      ..strokeCap = StrokeCap.round
      ..strokeJoin = StrokeJoin.round;

    final path = Path();
    final padding = 20.0;
    final width = size.width - (padding * 2);
    final height = size.height - (padding * 2);

    // Calculate points
    final points = <Offset>[];
    for (int i = 0; i < pitchData.length; i++) {
      final x = padding + (i / (pitchData.length - 1)) * width;
      // Invert Y because canvas Y grows downward
      final y = padding + height - (pitchData[i] * height);
      points.add(Offset(x, y));
    }

    // Draw smooth curve through points
    if (points.isNotEmpty) {
      path.moveTo(points.first.dx, points.first.dy);

      if (points.length > 2) {
        // Use quadratic bezier for smooth curves
        for (int i = 0; i < points.length - 1; i++) {
          final p0 = points[i];
          final p1 = points[i + 1];
          final cp = Offset((p0.dx + p1.dx) / 2, (p0.dy + p1.dy) / 2);
          path.quadraticBezierTo(p0.dx, p0.dy, cp.dx, cp.dy);
        }
        path.lineTo(points.last.dx, points.last.dy);
      } else {
        for (final point in points.skip(1)) {
          path.lineTo(point.dx, point.dy);
        }
      }
    }

    if (isDashed) {
      // Draw dashed line
      _drawDashedPath(canvas, path, paint, dashWidth: 8, dashSpace: 4);
    } else {
      canvas.drawPath(path, paint);
    }

    // Draw points
    final pointPaint = Paint()
      ..color = color
      ..style = PaintingStyle.fill;

    for (final point in points) {
      canvas.drawCircle(point, strokeWidth / 2, pointPaint);
    }
  }

  void _drawDashedPath(
    Canvas canvas,
    Path path,
    Paint paint, {
    required double dashWidth,
    required double dashSpace,
  }) {
    final pathMetrics = path.computeMetrics();
    for (final metric in pathMetrics) {
      double distance = 0.0;
      while (distance < metric.length) {
        final nextDistance = math.min(distance + dashWidth, metric.length);
        final segment = metric.extractPath(distance, nextDistance);
        canvas.drawPath(segment, paint);
        distance = nextDistance + dashSpace;
      }
    }
  }

  @override
  bool shouldRepaint(ToneContourPainter oldDelegate) {
    return oldDelegate.pitchData != pitchData || oldDelegate.color != color;
  }
}

/// Painter for background grid
class GridPainter extends CustomPainter {
  @override
  void paint(Canvas canvas, Size size) {
    final paint = Paint()
      ..color = Colors.grey.shade300
      ..strokeWidth = 0.5;

    final padding = 20.0;

    // Horizontal lines (pitch levels)
    for (int i = 0; i <= 5; i++) {
      final y = padding + (i / 5) * (size.height - padding * 2);
      canvas.drawLine(
        Offset(padding, y),
        Offset(size.width - padding, y),
        paint,
      );
    }

    // Vertical lines (time)
    for (int i = 0; i <= 4; i++) {
      final x = padding + (i / 4) * (size.width - padding * 2);
      canvas.drawLine(
        Offset(x, padding),
        Offset(x, size.height - padding),
        paint,
      );
    }
  }

  @override
  bool shouldRepaint(GridPainter oldDelegate) => false;
}

/// Pitch indicator widget showing current pitch vs target
class PitchIndicator extends StatelessWidget {
  final double currentPitch; // 0.0 to 1.0
  final double targetPitch; // 0.0 to 1.0
  final String status;
  final double height;

  const PitchIndicator({
    Key? key,
    required this.currentPitch,
    required this.targetPitch,
    required this.status,
    this.height = 60.0,
  }) : super(key: key);

  Color _getStatusColor() {
    switch (status) {
      case 'excellent':
        return Colors.green;
      case 'good':
        return Colors.lightGreen;
      case 'okay':
        return Colors.yellow;
      case 'off':
        return Colors.red.shade400;
      default:
        return Colors.grey;
    }
  }

  @override
  Widget build(BuildContext context) {
    return Container(
      height: height,
      padding: const EdgeInsets.symmetric(horizontal: 20),
      child: Stack(
        alignment: Alignment.centerLeft,
        children: [
          // Background bar
          Container(
            width: double.infinity,
            height: 8,
            decoration: BoxDecoration(
              color: Colors.grey.shade300,
              borderRadius: BorderRadius.circular(4),
            ),
          ),

          // Target indicator
          Positioned(
            left: (MediaQuery.of(context).size.width - 40) * targetPitch,
            child: Container(
              width: 4,
              height: height,
              decoration: BoxDecoration(
                color: Colors.blue.shade300,
                borderRadius: BorderRadius.circular(2),
              ),
            ),
          ),

          // Current pitch indicator
          AnimatedPositioned(
            duration: const Duration(milliseconds: 100),
            left: (MediaQuery.of(context).size.width - 40) * currentPitch - 15,
            child: Container(
              width: 30,
              height: 30,
              decoration: BoxDecoration(
                color: _getStatusColor(),
                shape: BoxShape.circle,
                boxShadow: [
                  BoxShadow(
                    color: _getStatusColor().withOpacity(0.5),
                    blurRadius: 8,
                    spreadRadius: 2,
                  ),
                ],
              ),
              child: const Icon(
                Icons.graphic_eq,
                color: Colors.white,
                size: 18,
              ),
            ),
          ),
        ],
      ),
    );
  }
}

/// Tone pattern display showing target tone shape
class TonePatternDisplay extends StatelessWidget {
  final List<int> chaoPattern; // e.g., [5, 5] for flat tone
  final String toneName;
  final String description;

  const TonePatternDisplay({
    Key? key,
    required this.chaoPattern,
    required this.toneName,
    required this.description,
  }) : super(key: key);

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              toneName,
              style: Theme.of(context).textTheme.titleMedium?.copyWith(
                    fontWeight: FontWeight.bold,
                  ),
            ),
            const SizedBox(height: 8),
            Text(
              description,
              style: Theme.of(context).textTheme.bodyMedium,
            ),
            const SizedBox(height: 12),
            Row(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Text(
                  'Pattern: ',
                  style: TextStyle(color: Colors.grey.shade600),
                ),
                ...chaoPattern.map((level) => Padding(
                      padding: const EdgeInsets.symmetric(horizontal: 4),
                      child: Container(
                        width: 40,
                        height: 40,
                        alignment: Alignment.center,
                        decoration: BoxDecoration(
                          color: Colors.blue.shade100,
                          borderRadius: BorderRadius.circular(8),
                        ),
                        child: Text(
                          level.toString(),
                          style: TextStyle(
                            fontSize: 20,
                            fontWeight: FontWeight.bold,
                            color: Colors.blue.shade700,
                          ),
                        ),
                      ),
                    )),
              ],
            ),
          ],
        ),
      ),
    );
  }
}
