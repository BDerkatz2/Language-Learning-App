"""Add performance indexes to existing tables

Revision ID: 8f90393a3f1b
Revises: 002_gamification
Create Date: 2026-01-07 01:11:33.973304

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '8f90393a3f1b'
down_revision: Union[str, None] = '002_gamification'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add indexes for common query patterns
    
    # User table - query by native/target languages
    op.create_index('ix_users_native_language', 'users', ['native_language'])
    op.create_index('ix_users_is_premium', 'users', ['is_premium'])
    
    # Learning plans - query by language and level
    op.create_index('ix_learning_plans_user_id', 'learning_plans', ['user_id'])
    op.create_index('ix_learning_plans_language', 'learning_plans', ['language'])
    
    # User progress - query by user and lesson
    op.create_index('ix_user_progress_user_id', 'user_progress', ['user_id'])
    op.create_index('ix_user_progress_lesson_id', 'user_progress', ['lesson_id'])
    op.create_index('ix_user_progress_completed', 'user_progress', ['completed'])
    
    # Speech analyses - query by user and language
    op.create_index('ix_speech_analyses_user_id', 'speech_analyses', ['user_id'])
    op.create_index('ix_speech_analyses_language', 'speech_analyses', ['language'])
    op.create_index('ix_speech_analyses_created_at', 'speech_analyses', ['created_at'])
    
    # Writing submissions - query by user and language
    op.create_index('ix_writing_submissions_user_id', 'writing_submissions', ['user_id'])
    op.create_index('ix_writing_submissions_language', 'writing_submissions', ['language'])
    op.create_index('ix_writing_submissions_created_at', 'writing_submissions', ['created_at'])
    
    # User achievements - query by user
    op.create_index('ix_user_achievements_user_id', 'user_achievements', ['user_id'])
    op.create_index('ix_user_achievements_achievement_id', 'user_achievements', ['achievement_id'])
    
    # Challenges - query by language, type, and dates
    op.create_index('ix_challenges_creator_id', 'challenges', ['creator_id'])
    op.create_index('ix_challenges_language', 'challenges', ['language'])
    op.create_index('ix_challenges_challenge_type', 'challenges', ['challenge_type'])
    op.create_index('ix_challenges_is_public', 'challenges', ['is_public'])
    op.create_index('ix_challenges_start_date', 'challenges', ['start_date'])


def downgrade() -> None:
    # Drop indexes in reverse order
    op.drop_index('ix_challenges_start_date')
    op.drop_index('ix_challenges_is_public')
    op.drop_index('ix_challenges_challenge_type')
    op.drop_index('ix_challenges_language')
    op.drop_index('ix_challenges_creator_id')
    
    op.drop_index('ix_user_achievements_achievement_id')
    op.drop_index('ix_user_achievements_user_id')
    
    op.drop_index('ix_writing_submissions_created_at')
    op.drop_index('ix_writing_submissions_language')
    op.drop_index('ix_writing_submissions_user_id')
    
    op.drop_index('ix_speech_analyses_created_at')
    op.drop_index('ix_speech_analyses_language')
    op.drop_index('ix_speech_analyses_user_id')
    
    op.drop_index('ix_user_progress_completed')
    op.drop_index('ix_user_progress_lesson_id')
    op.drop_index('ix_user_progress_user_id')
    
    op.drop_index('ix_learning_plans_language')
    op.drop_index('ix_learning_plans_user_id')
    
    op.drop_index('ix_users_is_premium')
    op.drop_index('ix_users_native_language')
