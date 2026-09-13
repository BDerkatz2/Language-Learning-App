import 'package:freezed_annotation/freezed_annotation.dart';

part 'onboarding_state.freezed.dart';
part 'onboarding_state.g.dart';

/// User proficiency levels
enum ProficiencyLevel {
  @JsonValue('beginner')
  beginner,
  @JsonValue('intermediate')
  intermediate,
  @JsonValue('advanced')
  advanced,
  @JsonValue('native')
  native,
}

/// Learning goal categories
enum LearningGoal {
  @JsonValue('travel')
  travel,
  @JsonValue('business')
  business,
  @JsonValue('academic')
  academic,
  @JsonValue('cultural')
  cultural,
  @JsonValue('test_prep')
  testPrep,
  @JsonValue('personal')
  personal,
}

/// Onboarding state model
@freezed
class OnboardingState with _$OnboardingState {
  const factory OnboardingState({
    String? selectedLanguage,
    ProficiencyLevel? proficiencyLevel,
    @Default([]) List<LearningGoal> learningGoals,
    @Default(0) int currentStep,
    @Default(false) bool isCompleted,
  }) = _OnboardingState;

  factory OnboardingState.fromJson(Map<String, dynamic> json) =>
      _$OnboardingStateFromJson(json);
}

/// Request model for completing onboarding
@freezed
class OnboardingCompleteRequest with _$OnboardingCompleteRequest {
  const factory OnboardingCompleteRequest({
    required String language,
    required ProficiencyLevel proficiencyLevel,
    required List<LearningGoal> learningGoals,
  }) = _OnboardingCompleteRequest;

  factory OnboardingCompleteRequest.fromJson(Map<String, dynamic> json) =>
      _$OnboardingCompleteRequestFromJson(json);
}
