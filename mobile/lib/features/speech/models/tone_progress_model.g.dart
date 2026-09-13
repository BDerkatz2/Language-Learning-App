// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'tone_progress_model.dart';

// **************************************************************************
// TypeAdapterGenerator
// **************************************************************************

class ToneProgressModelAdapter extends TypeAdapter<ToneProgressModel> {
  @override
  final int typeId = 3;

  @override
  ToneProgressModel read(BinaryReader reader) {
    final numOfFields = reader.readByte();
    final fields = <int, dynamic>{
      for (int i = 0; i < numOfFields; i++) reader.readByte(): reader.read(),
    };
    return ToneProgressModel(
      userId: fields[0] as String,
      language: fields[1] as String,
      phrase: fields[2] as String,
      attemptCount: fields[3] as int,
      bestScore: fields[4] as double,
      averageScore: fields[5] as double,
      lastAttempt: fields[6] as DateTime,
      firstAttempt: fields[7] as DateTime,
      attempts: (fields[8] as List?)?.cast<ToneAttempt>(),
      metadata: (fields[9] as Map?)?.cast<String, dynamic>(),
    );
  }

  @override
  void write(BinaryWriter writer, ToneProgressModel obj) {
    writer
      ..writeByte(10)
      ..writeByte(0)
      ..write(obj.userId)
      ..writeByte(1)
      ..write(obj.language)
      ..writeByte(2)
      ..write(obj.phrase)
      ..writeByte(3)
      ..write(obj.attemptCount)
      ..writeByte(4)
      ..write(obj.bestScore)
      ..writeByte(5)
      ..write(obj.averageScore)
      ..writeByte(6)
      ..write(obj.lastAttempt)
      ..writeByte(7)
      ..write(obj.firstAttempt)
      ..writeByte(8)
      ..write(obj.attempts)
      ..writeByte(9)
      ..write(obj.metadata);
  }

  @override
  int get hashCode => typeId.hashCode;

  @override
  bool operator ==(Object other) =>
      identical(this, other) ||
      other is ToneProgressModelAdapter &&
          runtimeType == other.runtimeType &&
          typeId == other.typeId;
}

class ToneAttemptAdapter extends TypeAdapter<ToneAttempt> {
  @override
  final int typeId = 4;

  @override
  ToneAttempt read(BinaryReader reader) {
    final numOfFields = reader.readByte();
    final fields = <int, dynamic>{
      for (int i = 0; i < numOfFields; i++) reader.readByte(): reader.read(),
    };
    return ToneAttempt(
      timestamp: fields[0] as DateTime,
      score: fields[1] as double,
      analysis: (fields[2] as Map).cast<String, dynamic>(),
      audioPath: fields[3] as String?,
      syncedToServer: fields[4] as bool,
    );
  }

  @override
  void write(BinaryWriter writer, ToneAttempt obj) {
    writer
      ..writeByte(5)
      ..writeByte(0)
      ..write(obj.timestamp)
      ..writeByte(1)
      ..write(obj.score)
      ..writeByte(2)
      ..write(obj.analysis)
      ..writeByte(3)
      ..write(obj.audioPath)
      ..writeByte(4)
      ..write(obj.syncedToServer);
  }

  @override
  int get hashCode => typeId.hashCode;

  @override
  bool operator ==(Object other) =>
      identical(this, other) ||
      other is ToneAttemptAdapter &&
          runtimeType == other.runtimeType &&
          typeId == other.typeId;
}
