// coverage:ignore-file
// GENERATED CODE - DO NOT MODIFY BY HAND
// ignore_for_file: type=lint
// ignore_for_file: unused_element, deprecated_member_use, deprecated_member_use_from_same_package, use_function_type_syntax_for_parameters, unnecessary_const, avoid_init_to_null, invalid_override_different_default_values_named, prefer_expression_function_bodies, annotate_overrides, invalid_annotation_target, unnecessary_question_mark

part of 'onboarding_state.dart';

// **************************************************************************
// FreezedGenerator
// **************************************************************************

T _$identity<T>(T value) => value;

final _privateConstructorUsedError = UnsupportedError(
    'It seems like you constructed your class using `MyClass._()`. This constructor is only meant to be used by freezed and you are not supposed to need it nor use it.\nPlease check the documentation here for more information: https://github.com/rrousselGit/freezed#adding-getters-and-methods-to-our-models');

OnboardingState _$OnboardingStateFromJson(Map<String, dynamic> json) {
  return _OnboardingState.fromJson(json);
}

/// @nodoc
mixin _$OnboardingState {
  String? get selectedLanguage => throw _privateConstructorUsedError;
  ProficiencyLevel? get proficiencyLevel => throw _privateConstructorUsedError;
  List<LearningGoal> get learningGoals => throw _privateConstructorUsedError;
  int get currentStep => throw _privateConstructorUsedError;
  bool get isCompleted => throw _privateConstructorUsedError;

  Map<String, dynamic> toJson() => throw _privateConstructorUsedError;
  @JsonKey(ignore: true)
  $OnboardingStateCopyWith<OnboardingState> get copyWith =>
      throw _privateConstructorUsedError;
}

/// @nodoc
abstract class $OnboardingStateCopyWith<$Res> {
  factory $OnboardingStateCopyWith(
          OnboardingState value, $Res Function(OnboardingState) then) =
      _$OnboardingStateCopyWithImpl<$Res, OnboardingState>;
  @useResult
  $Res call(
      {String? selectedLanguage,
      ProficiencyLevel? proficiencyLevel,
      List<LearningGoal> learningGoals,
      int currentStep,
      bool isCompleted});
}

/// @nodoc
class _$OnboardingStateCopyWithImpl<$Res, $Val extends OnboardingState>
    implements $OnboardingStateCopyWith<$Res> {
  _$OnboardingStateCopyWithImpl(this._value, this._then);

  // ignore: unused_field
  final $Val _value;
  // ignore: unused_field
  final $Res Function($Val) _then;

  @pragma('vm:prefer-inline')
  @override
  $Res call({
    Object? selectedLanguage = freezed,
    Object? proficiencyLevel = freezed,
    Object? learningGoals = null,
    Object? currentStep = null,
    Object? isCompleted = null,
  }) {
    return _then(_value.copyWith(
      selectedLanguage: freezed == selectedLanguage
          ? _value.selectedLanguage
          : selectedLanguage // ignore: cast_nullable_to_non_nullable
              as String?,
      proficiencyLevel: freezed == proficiencyLevel
          ? _value.proficiencyLevel
          : proficiencyLevel // ignore: cast_nullable_to_non_nullable
              as ProficiencyLevel?,
      learningGoals: null == learningGoals
          ? _value.learningGoals
          : learningGoals // ignore: cast_nullable_to_non_nullable
              as List<LearningGoal>,
      currentStep: null == currentStep
          ? _value.currentStep
          : currentStep // ignore: cast_nullable_to_non_nullable
              as int,
      isCompleted: null == isCompleted
          ? _value.isCompleted
          : isCompleted // ignore: cast_nullable_to_non_nullable
              as bool,
    ) as $Val);
  }
}

/// @nodoc
abstract class _$$OnboardingStateImplCopyWith<$Res>
    implements $OnboardingStateCopyWith<$Res> {
  factory _$$OnboardingStateImplCopyWith(_$OnboardingStateImpl value,
          $Res Function(_$OnboardingStateImpl) then) =
      __$$OnboardingStateImplCopyWithImpl<$Res>;
  @override
  @useResult
  $Res call(
      {String? selectedLanguage,
      ProficiencyLevel? proficiencyLevel,
      List<LearningGoal> learningGoals,
      int currentStep,
      bool isCompleted});
}

/// @nodoc
class __$$OnboardingStateImplCopyWithImpl<$Res>
    extends _$OnboardingStateCopyWithImpl<$Res, _$OnboardingStateImpl>
    implements _$$OnboardingStateImplCopyWith<$Res> {
  __$$OnboardingStateImplCopyWithImpl(
      _$OnboardingStateImpl _value, $Res Function(_$OnboardingStateImpl) _then)
      : super(_value, _then);

  @pragma('vm:prefer-inline')
  @override
  $Res call({
    Object? selectedLanguage = freezed,
    Object? proficiencyLevel = freezed,
    Object? learningGoals = null,
    Object? currentStep = null,
    Object? isCompleted = null,
  }) {
    return _then(_$OnboardingStateImpl(
      selectedLanguage: freezed == selectedLanguage
          ? _value.selectedLanguage
          : selectedLanguage // ignore: cast_nullable_to_non_nullable
              as String?,
      proficiencyLevel: freezed == proficiencyLevel
          ? _value.proficiencyLevel
          : proficiencyLevel // ignore: cast_nullable_to_non_nullable
              as ProficiencyLevel?,
      learningGoals: null == learningGoals
          ? _value._learningGoals
          : learningGoals // ignore: cast_nullable_to_non_nullable
              as List<LearningGoal>,
      currentStep: null == currentStep
          ? _value.currentStep
          : currentStep // ignore: cast_nullable_to_non_nullable
              as int,
      isCompleted: null == isCompleted
          ? _value.isCompleted
          : isCompleted // ignore: cast_nullable_to_non_nullable
              as bool,
    ));
  }
}

/// @nodoc
@JsonSerializable()
class _$OnboardingStateImpl implements _OnboardingState {
  const _$OnboardingStateImpl(
      {this.selectedLanguage,
      this.proficiencyLevel,
      final List<LearningGoal> learningGoals = const [],
      this.currentStep = 0,
      this.isCompleted = false})
      : _learningGoals = learningGoals;

  factory _$OnboardingStateImpl.fromJson(Map<String, dynamic> json) =>
      _$$OnboardingStateImplFromJson(json);

  @override
  final String? selectedLanguage;
  @override
  final ProficiencyLevel? proficiencyLevel;
  final List<LearningGoal> _learningGoals;
  @override
  @JsonKey()
  List<LearningGoal> get learningGoals {
    if (_learningGoals is EqualUnmodifiableListView) return _learningGoals;
    // ignore: implicit_dynamic_type
    return EqualUnmodifiableListView(_learningGoals);
  }

  @override
  @JsonKey()
  final int currentStep;
  @override
  @JsonKey()
  final bool isCompleted;

  @override
  String toString() {
    return 'OnboardingState(selectedLanguage: $selectedLanguage, proficiencyLevel: $proficiencyLevel, learningGoals: $learningGoals, currentStep: $currentStep, isCompleted: $isCompleted)';
  }

  @override
  bool operator ==(Object other) {
    return identical(this, other) ||
        (other.runtimeType == runtimeType &&
            other is _$OnboardingStateImpl &&
            (identical(other.selectedLanguage, selectedLanguage) ||
                other.selectedLanguage == selectedLanguage) &&
            (identical(other.proficiencyLevel, proficiencyLevel) ||
                other.proficiencyLevel == proficiencyLevel) &&
            const DeepCollectionEquality()
                .equals(other._learningGoals, _learningGoals) &&
            (identical(other.currentStep, currentStep) ||
                other.currentStep == currentStep) &&
            (identical(other.isCompleted, isCompleted) ||
                other.isCompleted == isCompleted));
  }

  @JsonKey(ignore: true)
  @override
  int get hashCode => Object.hash(
      runtimeType,
      selectedLanguage,
      proficiencyLevel,
      const DeepCollectionEquality().hash(_learningGoals),
      currentStep,
      isCompleted);

  @JsonKey(ignore: true)
  @override
  @pragma('vm:prefer-inline')
  _$$OnboardingStateImplCopyWith<_$OnboardingStateImpl> get copyWith =>
      __$$OnboardingStateImplCopyWithImpl<_$OnboardingStateImpl>(
          this, _$identity);

  @override
  Map<String, dynamic> toJson() {
    return _$$OnboardingStateImplToJson(
      this,
    );
  }
}

abstract class _OnboardingState implements OnboardingState {
  const factory _OnboardingState(
      {final String? selectedLanguage,
      final ProficiencyLevel? proficiencyLevel,
      final List<LearningGoal> learningGoals,
      final int currentStep,
      final bool isCompleted}) = _$OnboardingStateImpl;

  factory _OnboardingState.fromJson(Map<String, dynamic> json) =
      _$OnboardingStateImpl.fromJson;

  @override
  String? get selectedLanguage;
  @override
  ProficiencyLevel? get proficiencyLevel;
  @override
  List<LearningGoal> get learningGoals;
  @override
  int get currentStep;
  @override
  bool get isCompleted;
  @override
  @JsonKey(ignore: true)
  _$$OnboardingStateImplCopyWith<_$OnboardingStateImpl> get copyWith =>
      throw _privateConstructorUsedError;
}

OnboardingCompleteRequest _$OnboardingCompleteRequestFromJson(
    Map<String, dynamic> json) {
  return _OnboardingCompleteRequest.fromJson(json);
}

/// @nodoc
mixin _$OnboardingCompleteRequest {
  String get language => throw _privateConstructorUsedError;
  ProficiencyLevel get proficiencyLevel => throw _privateConstructorUsedError;
  List<LearningGoal> get learningGoals => throw _privateConstructorUsedError;

  Map<String, dynamic> toJson() => throw _privateConstructorUsedError;
  @JsonKey(ignore: true)
  $OnboardingCompleteRequestCopyWith<OnboardingCompleteRequest> get copyWith =>
      throw _privateConstructorUsedError;
}

/// @nodoc
abstract class $OnboardingCompleteRequestCopyWith<$Res> {
  factory $OnboardingCompleteRequestCopyWith(OnboardingCompleteRequest value,
          $Res Function(OnboardingCompleteRequest) then) =
      _$OnboardingCompleteRequestCopyWithImpl<$Res, OnboardingCompleteRequest>;
  @useResult
  $Res call(
      {String language,
      ProficiencyLevel proficiencyLevel,
      List<LearningGoal> learningGoals});
}

/// @nodoc
class _$OnboardingCompleteRequestCopyWithImpl<$Res,
        $Val extends OnboardingCompleteRequest>
    implements $OnboardingCompleteRequestCopyWith<$Res> {
  _$OnboardingCompleteRequestCopyWithImpl(this._value, this._then);

  // ignore: unused_field
  final $Val _value;
  // ignore: unused_field
  final $Res Function($Val) _then;

  @pragma('vm:prefer-inline')
  @override
  $Res call({
    Object? language = null,
    Object? proficiencyLevel = null,
    Object? learningGoals = null,
  }) {
    return _then(_value.copyWith(
      language: null == language
          ? _value.language
          : language // ignore: cast_nullable_to_non_nullable
              as String,
      proficiencyLevel: null == proficiencyLevel
          ? _value.proficiencyLevel
          : proficiencyLevel // ignore: cast_nullable_to_non_nullable
              as ProficiencyLevel,
      learningGoals: null == learningGoals
          ? _value.learningGoals
          : learningGoals // ignore: cast_nullable_to_non_nullable
              as List<LearningGoal>,
    ) as $Val);
  }
}

/// @nodoc
abstract class _$$OnboardingCompleteRequestImplCopyWith<$Res>
    implements $OnboardingCompleteRequestCopyWith<$Res> {
  factory _$$OnboardingCompleteRequestImplCopyWith(
          _$OnboardingCompleteRequestImpl value,
          $Res Function(_$OnboardingCompleteRequestImpl) then) =
      __$$OnboardingCompleteRequestImplCopyWithImpl<$Res>;
  @override
  @useResult
  $Res call(
      {String language,
      ProficiencyLevel proficiencyLevel,
      List<LearningGoal> learningGoals});
}

/// @nodoc
class __$$OnboardingCompleteRequestImplCopyWithImpl<$Res>
    extends _$OnboardingCompleteRequestCopyWithImpl<$Res,
        _$OnboardingCompleteRequestImpl>
    implements _$$OnboardingCompleteRequestImplCopyWith<$Res> {
  __$$OnboardingCompleteRequestImplCopyWithImpl(
      _$OnboardingCompleteRequestImpl _value,
      $Res Function(_$OnboardingCompleteRequestImpl) _then)
      : super(_value, _then);

  @pragma('vm:prefer-inline')
  @override
  $Res call({
    Object? language = null,
    Object? proficiencyLevel = null,
    Object? learningGoals = null,
  }) {
    return _then(_$OnboardingCompleteRequestImpl(
      language: null == language
          ? _value.language
          : language // ignore: cast_nullable_to_non_nullable
              as String,
      proficiencyLevel: null == proficiencyLevel
          ? _value.proficiencyLevel
          : proficiencyLevel // ignore: cast_nullable_to_non_nullable
              as ProficiencyLevel,
      learningGoals: null == learningGoals
          ? _value._learningGoals
          : learningGoals // ignore: cast_nullable_to_non_nullable
              as List<LearningGoal>,
    ));
  }
}

/// @nodoc
@JsonSerializable()
class _$OnboardingCompleteRequestImpl implements _OnboardingCompleteRequest {
  const _$OnboardingCompleteRequestImpl(
      {required this.language,
      required this.proficiencyLevel,
      required final List<LearningGoal> learningGoals})
      : _learningGoals = learningGoals;

  factory _$OnboardingCompleteRequestImpl.fromJson(Map<String, dynamic> json) =>
      _$$OnboardingCompleteRequestImplFromJson(json);

  @override
  final String language;
  @override
  final ProficiencyLevel proficiencyLevel;
  final List<LearningGoal> _learningGoals;
  @override
  List<LearningGoal> get learningGoals {
    if (_learningGoals is EqualUnmodifiableListView) return _learningGoals;
    // ignore: implicit_dynamic_type
    return EqualUnmodifiableListView(_learningGoals);
  }

  @override
  String toString() {
    return 'OnboardingCompleteRequest(language: $language, proficiencyLevel: $proficiencyLevel, learningGoals: $learningGoals)';
  }

  @override
  bool operator ==(Object other) {
    return identical(this, other) ||
        (other.runtimeType == runtimeType &&
            other is _$OnboardingCompleteRequestImpl &&
            (identical(other.language, language) ||
                other.language == language) &&
            (identical(other.proficiencyLevel, proficiencyLevel) ||
                other.proficiencyLevel == proficiencyLevel) &&
            const DeepCollectionEquality()
                .equals(other._learningGoals, _learningGoals));
  }

  @JsonKey(ignore: true)
  @override
  int get hashCode => Object.hash(runtimeType, language, proficiencyLevel,
      const DeepCollectionEquality().hash(_learningGoals));

  @JsonKey(ignore: true)
  @override
  @pragma('vm:prefer-inline')
  _$$OnboardingCompleteRequestImplCopyWith<_$OnboardingCompleteRequestImpl>
      get copyWith => __$$OnboardingCompleteRequestImplCopyWithImpl<
          _$OnboardingCompleteRequestImpl>(this, _$identity);

  @override
  Map<String, dynamic> toJson() {
    return _$$OnboardingCompleteRequestImplToJson(
      this,
    );
  }
}

abstract class _OnboardingCompleteRequest implements OnboardingCompleteRequest {
  const factory _OnboardingCompleteRequest(
          {required final String language,
          required final ProficiencyLevel proficiencyLevel,
          required final List<LearningGoal> learningGoals}) =
      _$OnboardingCompleteRequestImpl;

  factory _OnboardingCompleteRequest.fromJson(Map<String, dynamic> json) =
      _$OnboardingCompleteRequestImpl.fromJson;

  @override
  String get language;
  @override
  ProficiencyLevel get proficiencyLevel;
  @override
  List<LearningGoal> get learningGoals;
  @override
  @JsonKey(ignore: true)
  _$$OnboardingCompleteRequestImplCopyWith<_$OnboardingCompleteRequestImpl>
      get copyWith => throw _privateConstructorUsedError;
}
