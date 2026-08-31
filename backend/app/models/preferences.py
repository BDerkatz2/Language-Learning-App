"""
User preferences and vocabulary tracking models
"""
from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, Text, Float, JSON
from sqlalchemy.sql import func
from app.core.database import Base
import uuid


def generate_uuid():
    return str(uuid.uuid4())


class UserPreferences(Base):
    """Store user app preferences and settings"""
    __tablename__ = "user_preferences"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    
    # Display preferences
    theme = Column(String, default="light")  # light, dark, auto
    language_display = Column(String, default="native")  # native, target, both
    
    # Notification settings
    notifications_enabled = Column(Boolean, default=True)
    daily_reminder_time = Column(String)  # HH:MM format
    streak_reminders = Column(Boolean, default=True)
    achievement_notifications = Column(Boolean, default=True)
    
    # Learning preferences
    daily_goal_minutes = Column(Integer, default=15)
    speech_practice_enabled = Column(Boolean, default=True)
    writing_practice_enabled = Column(Boolean, default=True)
    game_mode_enabled = Column(Boolean, default=True)
    
    # Audio settings
    playback_speed = Column(Float, default=1.0)  # 0.5 to 2.0
    audio_quality = Column(String, default="high")  # low, medium, high
    
    # Privacy settings
    profile_visibility = Column(String, default="friends")  # public, friends, private
    leaderboard_visible = Column(Boolean, default=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class VocabularyItem(Base):
    """Track user's learned vocabulary with spaced repetition"""
    __tablename__ = "vocabulary_items"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Word information
    word = Column(String, nullable=False)
    translation = Column(String, nullable=False)
    language = Column(String, nullable=False, index=True)
    pronunciation = Column(String)  # IPA or romanization
    audio_url = Column(String)
    
    # Context and usage
    example_sentence = Column(Text)
    part_of_speech = Column(String)  # noun, verb, adjective, etc.
    difficulty_level = Column(String)  # beginner, intermediate, advanced
    
    # Learning progress
    mastery_level = Column(Integer, default=0)  # 0-5, SRS level
    times_reviewed = Column(Integer, default=0)
    times_correct = Column(Integer, default=0)
    times_incorrect = Column(Integer, default=0)
    
    # Spaced repetition scheduling
    next_review_date = Column(DateTime(timezone=True), index=True)
    last_reviewed_at = Column(DateTime(timezone=True))
    
    # Metadata
    source = Column(String)  # lesson, challenge, manual_add
    tags = Column(JSON)  # Custom user tags
    notes = Column(Text)  # User's personal notes
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class VocabularyReview(Base):
    """Track individual vocabulary review sessions"""
    __tablename__ = "vocabulary_reviews"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    vocabulary_id = Column(String, ForeignKey("vocabulary_items.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Review details
    was_correct = Column(Boolean, nullable=False)
    confidence_level = Column(Integer)  # 1-5, how confident user felt
    time_taken_seconds = Column(Integer)
    review_type = Column(String)  # recall, recognition, production
    
    # Performance
    previous_mastery_level = Column(Integer)
    new_mastery_level = Column(Integer)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
