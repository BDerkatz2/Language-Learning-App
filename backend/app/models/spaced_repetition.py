"""Spaced Repetition System models"""
from sqlalchemy import Column, String, Integer, Float, DateTime, JSON, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from app.core.database import Base


class ReviewItem(Base):
    """Item in the spaced repetition system"""
    __tablename__ = "review_items"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    language = Column(String(10), nullable=False, index=True)

    # Content
    item_type = Column(String(50), nullable=False)  # word, phrase, tone, grammar
    content = Column(Text, nullable=False)
    translation = Column(Text, nullable=False)
    context = Column(Text, nullable=True)
    item_metadata = Column("metadata", JSON, nullable=True)  # pronunciation, tone marks, etc.

    # SM-2 Algorithm fields
    ease_factor = Column(Float, default=2.5, nullable=False)
    interval = Column(Integer, default=1, nullable=False)  # days
    next_review = Column(DateTime, nullable=False, index=True)
    last_review = Column(DateTime, nullable=True)

    # Statistics
    review_count = Column(Integer, default=0, nullable=False)
    consecutive_correct = Column(Integer, default=0, nullable=False)
    consecutive_incorrect = Column(Integer, default=0, nullable=False)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="review_items")
    review_results = relationship("ReviewResult", back_populates="review_item", cascade="all, delete-orphan")


class ReviewResult(Base):
    """Record of a single review session"""
    __tablename__ = "review_results"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    review_item_id = Column(String, ForeignKey("review_items.id"), nullable=False, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)

    # Review data
    quality = Column(Integer, nullable=False)  # 0-5 SM-2 quality rating
    time_spent_seconds = Column(Integer, nullable=False)
    reviewed_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    # State after review
    interval_after = Column(Integer, nullable=False)
    ease_factor_after = Column(Float, nullable=False)

    # Relationships
    review_item = relationship("ReviewItem", back_populates="review_results")
    user = relationship("User")


class DailyChallenge(Base):
    """Generated daily challenges"""
    __tablename__ = "daily_challenges"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    language = Column(String(10), nullable=False)

    # Challenge content
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    difficulty = Column(String(20), nullable=False)
    challenge_data = Column(JSON, nullable=False)  # exercises, questions, etc.

    # Metadata
    generated_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    expires_at = Column(DateTime, nullable=False, index=True)
    completed_at = Column(DateTime, nullable=True)
    score = Column(Integer, nullable=True)
    time_spent_seconds = Column(Integer, nullable=True)

    # Relationships
    user = relationship("User")


class GeneratedLesson(Base):
    """AI-generated personalized lessons"""
    __tablename__ = "generated_lessons"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    language = Column(String(10), nullable=False)

    # Lesson content
    title = Column(String(200), nullable=False)
    topic = Column(String(100), nullable=True)
    difficulty = Column(String(20), nullable=False)
    lesson_data = Column(JSON, nullable=False)  # Complete lesson structure

    # Personalization
    focus_skills = Column(JSON, nullable=True)  # ["tone", "pronunciation"]
    included_reviews = Column(JSON, nullable=True)  # SRS items included

    # Status
    generated_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    progress_percent = Column(Integer, default=0)

    # Results
    score = Column(Integer, nullable=True)
    time_spent_seconds = Column(Integer, nullable=True)

    # Relationships
    user = relationship("User")
