"""
Updated database models for language learning system
Includes: LanguageProfile, UserLanguageProgress, AIConversation, LearningGoal, VocabularyProgress
"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, Text, Float, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import uuid


def generate_uuid():
    return str(uuid.uuid4())


class LanguageProfile(Base):
    """
    Master table of all 305 supported languages
    """
    __tablename__ = "language_profiles"

    language_code = Column(String(10), primary_key=True)
    language_name = Column(String(100), nullable=False)
    region = Column(String(50))

    # Language characteristics
    is_tonal = Column(Boolean, default=False)
    is_pitch_accent = Column(Boolean, default=False)
    number_of_tones = Column(Integer)
    writing_system = Column(String(100))
    support_level = Column(String(20))  # FULL, BASIC, EXPERIMENTAL
    estimated_speakers = Column(Integer)  # in millions

    # AI Configuration per language
    ai_model_config = Column(JSONB, default={})
    available_features = Column(JSONB, default=[])

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user_progress = relationship("UserLanguageProgress", back_populates="language")
    ai_conversations = relationship("AIConversation", back_populates="language")
    learning_goals = relationship("LearningGoal", back_populates="language")
    vocabulary_items = relationship("VocabularyProgress", back_populates="language")


class UserLanguageProgress(Base):
    """
    Tracks user's progress in each language they're learning
    One user can learn multiple languages (1-to-many from User)
    """
    __tablename__ = "user_language_progress"

    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    language_code = Column(String(10), ForeignKey("language_profiles.language_code"), nullable=False)

    # Progress metrics
    level = Column(String(20), default='A1')  # CEFR: A1, A2, B1, B2, C1, C2
    xp_points = Column(Integer, default=0)
    streak_days = Column(Integer, default=0)
    total_study_hours = Column(Float, default=0.0)
    lessons_completed = Column(Integer, default=0)
    exercises_completed = Column(Integer, default=0)

    # AI Personalization data
    learning_style = Column(String(50))  # visual, auditory, kinesthetic, reading_writing
    learning_pace = Column(String(20), default='moderate')  # slow, moderate, fast
    weak_areas = Column(JSONB, default=[])  # [grammar, pronunciation, vocabulary, listening]
    strong_areas = Column(JSONB, default=[])
    mastered_topics = Column(JSONB, default=[])
    current_focus_topics = Column(JSONB, default=[])

    # Pronunciation tracking (critical for tonal/pitch-accent languages)
    pronunciation_accuracy = Column(JSONB, default={})  # {phoneme: accuracy_score}
    tone_accuracy = Column(JSONB, default={})  # {tone_number: accuracy_score}

    # Engagement metrics
    last_practice_date = Column(DateTime(timezone=True))
    average_session_duration = Column(Float, default=0.0)  # minutes
    preferred_practice_time = Column(String(20))  # morning, afternoon, evening, night

    # Timestamps
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    last_practiced_at = Column(DateTime(timezone=True))
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Constraints
    __table_args__ = (
        UniqueConstraint('user_id', 'language_code', name='uq_user_language'),
    )

    # Relationships
    user = relationship("User", back_populates="language_progress")
    language = relationship("LanguageProfile", back_populates="user_progress")


class AIConversation(Base):
    """
    Tracks AI conversation sessions for analytics and improvement
    """
    __tablename__ = "ai_conversations"

    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    language_code = Column(String(10), ForeignKey("language_profiles.language_code"), nullable=False)

    conversation_type = Column(String(50))  # practice, correction, explanation, tutoring
    session_id = Column(String)  # Groups related messages
    message_count = Column(Integer, default=0)
    duration_seconds = Column(Integer, default=0)

    # AI effectiveness tracking
    topics_covered = Column(JSONB, default=[])
    corrections_made = Column(Integer, default=0)
    user_satisfaction_score = Column(Float)  # 1-5 rating
    ai_model_used = Column(String(50), default='claude-sonnet-4')

    # Detailed feedback
    user_feedback = Column(Text)
    effectiveness_notes = Column(JSONB, default={})

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    ended_at = Column(DateTime(timezone=True))

    # Relationships
    user = relationship("User")
    language = relationship("LanguageProfile", back_populates="ai_conversations")


class LearningGoal(Base):
    """
    User-defined learning goals per language
    """
    __tablename__ = "learning_goals"

    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    language_code = Column(String(10), ForeignKey("language_profiles.language_code"), nullable=False)

    goal_type = Column(String(50))  # fluency, travel, business, exam, cultural
    goal_description = Column(Text)
    target_level = Column(String(20))  # Target CEFR level
    target_date = Column(DateTime(timezone=True))
    priority = Column(String(20), default='medium')  # low, medium, high

    is_active = Column(Boolean, default=True)
    is_completed = Column(Boolean, default=False)
    progress_percentage = Column(Float, default=0.0)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True))
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("User")
    language = relationship("LanguageProfile", back_populates="learning_goals")


class VocabularyProgress(Base):
    """
    Tracks individual words learned per language (spaced repetition)
    """
    __tablename__ = "vocabulary_progress"

    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    language_code = Column(String(10), ForeignKey("language_profiles.language_code"), nullable=False)

    word = Column(String(200), nullable=False)
    translation = Column(String(200))
    context_sentence = Column(Text)

    # Spaced repetition data (SM-2 algorithm)
    mastery_level = Column(Integer, default=0)  # 0-5
    next_review_date = Column(DateTime(timezone=True))
    review_count = Column(Integer, default=0)
    correct_count = Column(Integer, default=0)
    incorrect_count = Column(Integer, default=0)
    easiness_factor = Column(Float, default=2.5)  # SM-2 algorithm
    interval_days = Column(Integer, default=1)

    # Audio/pronunciation (especially for tonal languages)
    has_audio = Column(Boolean, default=False)
    pronunciation_attempts = Column(Integer, default=0)
    pronunciation_accuracy = Column(Float)

    learned_at = Column(DateTime(timezone=True), server_default=func.now())
    last_reviewed_at = Column(DateTime(timezone=True))

    # Constraints
    __table_args__ = (
        UniqueConstraint('user_id', 'language_code', 'word', name='uq_user_language_word'),
    )

    # Relationships
    user = relationship("User")
    language = relationship("LanguageProfile", back_populates="vocabulary_items")


# Update User model to add new relationships
# (Add these to your existing user.py)
"""
In app/models/user.py, add to User class:

    # New relationships for language learning
    language_progress = relationship("UserLanguageProgress", back_populates="user")

"""
