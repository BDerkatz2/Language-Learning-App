// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'onboarding_state.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

_$OnboardingStateImpl _$$OnboardingStateImplFromJson(
        Map<String, dynamic> json) =>
    _$OnboardingStateImpl(
      selectedLanguage: json['selectedLanguage'] as String?,
      proficiencyLevel: $enumDecodeNullable(
          _$ProficiencyLevelEnumMap, json['proficiencyLevel']),
      learningGoals: (json['learningGoals'] as List<dynamic>?)
              ?.map((e) => $enumDecode(_$LearningGoalEnumMap, e))
              .toList() ??
          const [],
      currentStep: (json['currentStep'] as num?)?.toInt() ?? 0,
      isCompleted: json['isCompleted'] as bool? ?? false,
    );

Map<String, dynamic> _$$OnboardingStateImplToJson(
        _$OnboardingStateImpl instance) =>
    <String, dynamic>{
      'selectedLanguage': instance.selectedLanguage,
      'proficiencyLevel': _$ProficiencyLevelEnumMap[instance.proficiencyLevel],
      'learningGoals':
          instance.learningGoals.map((e) => _$LearningGoalEnumMap[e]!).toList(),
      'currentStep': instance.currentStep,
      'isCompleted': instance.isCompleted,
    };

const _$ProficiencyLevelEnumMap = {
  ProficiencyLevel.beginner: 'beginner',
  ProficiencyLevel.intermediate: 'intermediate',
  ProficiencyLevel.advanced: 'advanced',
  ProficiencyLevel.native: 'native',
};

const _$LearningGoalEnumMap = {
  LearningGoal.travel: 'travel',
  LearningGoal.business: 'business',
  LearningGoal.academic: 'academic',
  LearningGoal.cultural: 'cultural',
  LearningGoal.testPrep: 'test_prep',
  LearningGoal.personal: 'personal',
};

_$OnboardingCompleteRequestImpl _$$OnboardingCompleteRequestImplFromJson(
        Map<String, dynamic> json) =>
    _$OnboardingCompleteRequestImpl(
      language: json['language'] as String,
      proficiencyLevel:
          $enumDecode(_$ProficiencyLevelEnumMap, json['proficiencyLevel']),
      learningGoals: (json['learningGoals'] as List<dynamic>)
          .map((e) => $enumDecode(_$LearningGoalEnumMap, e))
          .toList(),
    );

Map<String, dynamic> _$$OnboardingCompleteRequestImplToJson(
        _$OnboardingCompleteRequestImpl instance) =>
    <String, dynamic>{
      'language': instance.language,
      'proficiencyLevel': _$ProficiencyLevelEnumMap[instance.proficiencyLevel]!,
      'learningGoals':
          instance.learningGoals.map((e) => _$LearningGoalEnumMap[e]!).toList(),
    };
