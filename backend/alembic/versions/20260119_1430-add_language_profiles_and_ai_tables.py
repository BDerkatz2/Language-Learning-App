"""add language profiles and AI personalization tables

Revision ID: 20260119_1430
Revises:
Create Date: 2026-01-19 14:30:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '20260119_1430'
down_revision = '20260114_0002'  # Latest migration
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create language_profiles table
    op.create_table(
        'language_profiles',
        sa.Column('language_code', sa.String(10), primary_key=True),
        sa.Column('language_name', sa.String(100), nullable=False),
        sa.Column('region', sa.String(50)),
        sa.Column('is_tonal', sa.Boolean, default=False),
        sa.Column('is_pitch_accent', sa.Boolean, default=False),
        sa.Column('number_of_tones', sa.Integer),
        sa.Column('writing_system', sa.String(100)),
        sa.Column('support_level', sa.String(20)),  # FULL, BASIC, EXPERIMENTAL
        sa.Column('estimated_speakers', sa.Integer),

        # AI Configuration per language
        sa.Column('ai_model_config', postgresql.JSONB, default={}),
        sa.Column('available_features', postgresql.JSONB, default=[]),

        # Metadata
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), onupdate=sa.func.now()),
    )

    # Create indexes for language_profiles
    op.create_index('idx_language_profiles_support_level', 'language_profiles', ['support_level'])
    op.create_index('idx_language_profiles_is_tonal', 'language_profiles', ['is_tonal'])
    op.create_index('idx_language_profiles_region', 'language_profiles', ['region'])


    # Create user_language_progress table
    op.create_table(
        'user_language_progress',
        sa.Column('id', sa.String, primary_key=True),
        sa.Column('user_id', sa.String, sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('language_code', sa.String(10), sa.ForeignKey('language_profiles.language_code'), nullable=False),

        # Progress metrics
        sa.Column('level', sa.String(20), default='A1'),  # CEFR levels: A1, A2, B1, B2, C1, C2
        sa.Column('xp_points', sa.Integer, default=0),
        sa.Column('streak_days', sa.Integer, default=0),
        sa.Column('total_study_hours', sa.Float, default=0.0),
        sa.Column('lessons_completed', sa.Integer, default=0),
        sa.Column('exercises_completed', sa.Integer, default=0),

        # AI Personalization data
        sa.Column('learning_style', sa.String(50)),  # visual, auditory, kinesthetic, reading_writing
        sa.Column('learning_pace', sa.String(20), default='moderate'),  # slow, moderate, fast
        sa.Column('weak_areas', postgresql.JSONB, default=[]),  # [grammar, pronunciation, vocabulary, listening]
        sa.Column('strong_areas', postgresql.JSONB, default=[]),
        sa.Column('mastered_topics', postgresql.JSONB, default=[]),
        sa.Column('current_focus_topics', postgresql.JSONB, default=[]),

        # Pronunciation tracking (for tonal/complex languages)
        sa.Column('pronunciation_accuracy', postgresql.JSONB, default={}),  # {phoneme: accuracy_score}
        sa.Column('tone_accuracy', postgresql.JSONB, default={}),  # {tone_number: accuracy_score}

        # Engagement metrics
        sa.Column('last_practice_date', sa.DateTime(timezone=True)),
        sa.Column('average_session_duration', sa.Float, default=0.0),  # minutes
        sa.Column('preferred_practice_time', sa.String(20)),  # morning, afternoon, evening, night

        # Timestamps
        sa.Column('started_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('last_practiced_at', sa.DateTime(timezone=True)),
        sa.Column('updated_at', sa.DateTime(timezone=True), onupdate=sa.func.now()),

        sa.UniqueConstraint('user_id', 'language_code', name='uq_user_language')
    )

    # Create indexes for user_language_progress (CRITICAL for performance with 305 languages)
    op.create_index('idx_user_lang_progress_user_id', 'user_language_progress', ['user_id'])
    op.create_index('idx_user_lang_progress_language', 'user_language_progress', ['language_code'])
    op.create_index('idx_user_lang_progress_composite', 'user_language_progress', ['user_id', 'language_code'])
    op.create_index('idx_user_lang_progress_level', 'user_language_progress', ['level'])
    op.create_index('idx_user_lang_progress_last_practiced', 'user_language_progress', ['last_practiced_at'])


    # Create ai_conversations table (tracking AI interactions)
    op.create_table(
        'ai_conversations',
        sa.Column('id', sa.String, primary_key=True),
        sa.Column('user_id', sa.String, sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('language_code', sa.String(10), sa.ForeignKey('language_profiles.language_code'), nullable=False),

        sa.Column('conversation_type', sa.String(50)),  # practice, correction, explanation, tutoring
        sa.Column('session_id', sa.String),  # Group related messages
        sa.Column('message_count', sa.Integer, default=0),
        sa.Column('duration_seconds', sa.Integer, default=0),

        # AI effectiveness tracking
        sa.Column('topics_covered', postgresql.JSONB, default=[]),
        sa.Column('corrections_made', sa.Integer, default=0),
        sa.Column('user_satisfaction_score', sa.Float),  # 1-5 rating
        sa.Column('ai_model_used', sa.String(50), default='claude-sonnet-4'),

        # Detailed feedback
        sa.Column('user_feedback', sa.Text),
        sa.Column('effectiveness_notes', postgresql.JSONB, default={}),

        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('ended_at', sa.DateTime(timezone=True)),
    )

    # Indexes for ai_conversations
    op.create_index('idx_ai_conv_user_id', 'ai_conversations', ['user_id'])
    op.create_index('idx_ai_conv_language', 'ai_conversations', ['language_code'])
    op.create_index('idx_ai_conv_composite', 'ai_conversations', ['user_id', 'language_code'])
    op.create_index('idx_ai_conv_session_id', 'ai_conversations', ['session_id'])
    op.create_index('idx_ai_conv_created_at', 'ai_conversations', ['created_at'])
    op.create_index('idx_ai_conv_type', 'ai_conversations', ['conversation_type'])


    # Create learning_goals table
    op.create_table(
        'learning_goals',
        sa.Column('id', sa.String, primary_key=True),
        sa.Column('user_id', sa.String, sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('language_code', sa.String(10), sa.ForeignKey('language_profiles.language_code'), nullable=False),

        sa.Column('goal_type', sa.String(50)),  # fluency, travel, business, exam, cultural
        sa.Column('goal_description', sa.Text),
        sa.Column('target_level', sa.String(20)),  # Target CEFR level
        sa.Column('target_date', sa.DateTime(timezone=True)),
        sa.Column('priority', sa.String(20), default='medium'),  # low, medium, high

        sa.Column('is_active', sa.Boolean, default=True),
        sa.Column('is_completed', sa.Boolean, default=False),
        sa.Column('progress_percentage', sa.Float, default=0.0),

        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('completed_at', sa.DateTime(timezone=True)),
        sa.Column('updated_at', sa.DateTime(timezone=True), onupdate=sa.func.now()),
    )

    # Indexes for learning_goals
    op.create_index('idx_learning_goals_user_id', 'learning_goals', ['user_id'])
    op.create_index('idx_learning_goals_language', 'learning_goals', ['language_code'])
    op.create_index('idx_learning_goals_is_active', 'learning_goals', ['is_active'])


    # Create vocabulary_progress table (tracks learned words per language)
    op.create_table(
        'vocabulary_progress',
        sa.Column('id', sa.String, primary_key=True),
        sa.Column('user_id', sa.String, sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('language_code', sa.String(10), sa.ForeignKey('language_profiles.language_code'), nullable=False),

        sa.Column('word', sa.String(200), nullable=False),
        sa.Column('translation', sa.String(200)),
        sa.Column('context_sentence', sa.Text),

        # Spaced repetition data
        sa.Column('mastery_level', sa.Integer, default=0),  # 0-5
        sa.Column('next_review_date', sa.DateTime(timezone=True)),
        sa.Column('review_count', sa.Integer, default=0),
        sa.Column('correct_count', sa.Integer, default=0),
        sa.Column('incorrect_count', sa.Integer, default=0),

        # Audio/pronunciation (for tonal languages)
        sa.Column('has_audio', sa.Boolean, default=False),
        sa.Column('pronunciation_attempts', sa.Integer, default=0),
        sa.Column('pronunciation_accuracy', sa.Float),

        sa.Column('learned_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('last_reviewed_at', sa.DateTime(timezone=True)),

        sa.UniqueConstraint('user_id', 'language_code', 'word', name='uq_user_language_word')
    )

    # Indexes for vocabulary_progress
    op.create_index('idx_vocab_progress_user_lang', 'vocabulary_progress', ['user_id', 'language_code'])
    op.create_index('idx_vocab_progress_next_review', 'vocabulary_progress', ['next_review_date'])
    op.create_index('idx_vocab_progress_mastery', 'vocabulary_progress', ['mastery_level'])


def downgrade() -> None:
    # Drop tables in reverse order
    op.drop_table('vocabulary_progress')
    op.drop_table('learning_goals')
    op.drop_table('ai_conversations')
    op.drop_table('user_language_progress')
    op.drop_table('language_profiles')
