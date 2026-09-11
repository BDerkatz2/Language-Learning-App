import 'package:flutter/material.dart';
import 'dart:math' as math;

class WaveformVisualizer extends StatefulWidget {
  final List<double> waveformData;
  final bool isRecording;
  final Color activeColor;
  final Color inactiveColor;

  const WaveformVisualizer({
    Key? key,
    required this.waveformData,
    required this.isRecording,
    this.activeColor = Colors.blue,
    this.inactiveColor = Colors.grey,
  }) : super(key: key);

  @override
  State<WaveformVisualizer> createState() => _WaveformVisualizerState();
}

class _WaveformVisualizerState extends State<WaveformVisualizer>
    with SingleTickerProviderStateMixin {
  late AnimationController _animationController;

  @override
  void initState() {
    super.initState();
    _animationController = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 100),
    );

    if (widget.isRecording) {
      _animationController.repeat(reverse: true);
    }
  }

  @override
  void didUpdateWidget(WaveformVisualizer oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (widget.isRecording && !oldWidget.isRecording) {
      _animationController.repeat(reverse: true);
    } else if (!widget.isRecording && oldWidget.isRecording) {
      _animationController.stop();
    }
  }

  @override
  void dispose() {
    _animationController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return AnimatedBuilder(
      animation: _animationController,
      builder: (context, child) {
        return CustomPaint(
          painter: WaveformPainter(
            waveformData: widget.waveformData,
            isRecording: widget.isRecording,
            activeColor: widget.activeColor,
            inactiveColor: widget.inactiveColor,
            animationValue: _animationController.value,
          ),
          size: Size.infinite,
        );
      },
    );
  }
}

class WaveformPainter extends CustomPainter {
  final List<double> waveformData;
  final bool isRecording;
  final Color activeColor;
  final Color inactiveColor;
  final double animationValue;

  WaveformPainter({
    required this.waveformData,
    required this.isRecording,
    required this.activeColor,
    required this.inactiveColor,
    required this.animationValue,
  });

  @override
  void paint(Canvas canvas, Size size) {
    if (waveformData.isEmpty) {
      _drawIdleState(canvas, size);
      return;
    }

    final paint = Paint()
      ..color = isRecording ? activeColor : inactiveColor
      ..strokeWidth = 2
      ..strokeCap = StrokeCap.round;

    final barWidth = size.width / waveformData.length;
    final centerY = size.height / 2;

    for (int i = 0; i < waveformData.length; i++) {
      final x = i * barWidth;

      // Normalize amplitude (-120 dB to 0 dB range)
      final normalizedAmplitude = (waveformData[i] + 120) / 120;
      final barHeight =
          (normalizedAmplitude * size.height * 0.8).clamp(2.0, size.height);

      // Draw bar from center
      canvas.drawLine(
        Offset(x, centerY - barHeight / 2),
        Offset(x, centerY + barHeight / 2),
        paint,
      );
    }
  }

  void _drawIdleState(Canvas canvas, Size size) {
    final paint = Paint()
      ..color = inactiveColor.withOpacity(0.3)
      ..strokeWidth = 2
      ..strokeCap = StrokeCap.round;

    final centerY = size.height / 2;
    final numBars = 50;
    final barWidth = size.width / numBars;

    for (int i = 0; i < numBars; i++) {
      final x = i * barWidth;

      // Create a sine wave pattern for idle state
      final phase = (i / numBars) * 2 * math.pi;
      final amplitude = math.sin(phase + animationValue * 2 * math.pi);
      final barHeight = (amplitude.abs() * size.height * 0.3 + 4);

      canvas.drawLine(
        Offset(x, centerY - barHeight / 2),
        Offset(x, centerY + barHeight / 2),
        paint,
      );
    }
  }

  @override
  bool shouldRepaint(WaveformPainter oldDelegate) {
    return oldDelegate.waveformData != waveformData ||
        oldDelegate.isRecording != isRecording ||
        oldDelegate.animationValue != animationValue;
  }
}
