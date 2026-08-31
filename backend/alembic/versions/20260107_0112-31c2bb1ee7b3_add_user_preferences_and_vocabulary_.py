"""Add user preferences and vocabulary tracking

Revision ID: 31c2bb1ee7b3
Revises: 8f90393a3f1b
Create Date: 2026-01-07 01:12:53.935774

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '31c2bb1ee7b3'
down_revision: Union[str, None] = '8f90393a3f1b'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create user preferences table
    op.create_table('user_preferences',
    sa.Column('id', sa.String(), nullable=False),
    sa.Column('user_id', sa.String(), nullable=False),
    sa.Column('theme', sa.String(), nullable=True),
    sa.Column('language_display', sa.String(), nullable=True),
    sa.Column('notifications_enabled', sa.Boolean(), nullable=True),
    sa.Column('daily_reminder_time', sa.String(), nullable=True),
    sa.Column('streak_reminders', sa.Boolean(), nullable=True),
    sa.Column('achievement_notifications', sa.Boolean(), nullable=True),
    sa.Column('daily_goal_minutes', sa.Integer(), nullable=True),
    sa.Column('speech_practice_enabled', sa.Boolean(), nullable=True),
    sa.Column('writing_practice_enabled', sa.Boolean(), nullable=True),
    sa.Column('game_mode_enabled', sa.Boolean(), nullable=True),
    sa.Column('playback_speed', sa.Float(), nullable=True),
    sa.Column('audio_quality', sa.String(), nullable=True),
    sa.Column('profile_visibility', sa.String(), nullable=True),
    sa.Column('leaderboard_visible', sa.Boolean(), nullable=True),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
    sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_user_preferences_user_id'), 'user_preferences', ['user_id'], unique=True)
    
    # Create vocabulary items table
    op.create_table('vocabulary_items',
    sa.Column('id', sa.String(), nullable=False),
    sa.Column('user_id', sa.String(), nullable=False),
    sa.Column('word', sa.String(), nullable=False),
    sa.Column('translation', sa.String(), nullable=False),
    sa.Column('language', sa.String(), nullable=False),
    sa.Column('pronunciation', sa.String(), nullable=True),
    sa.Column('audio_url', sa.String(), nullable=True),
    sa.Column('example_sentence', sa.Text(), nullable=True),
    sa.Column('part_of_speech', sa.String(), nullable=True),
    sa.Column('difficulty_level', sa.String(), nullable=True),
    sa.Column('mastery_level', sa.Integer(), nullable=True),
    sa.Column('times_reviewed', sa.Integer(), nullable=True),
    sa.Column('times_correct', sa.Integer(), nullable=True),
    sa.Column('times_incorrect', sa.Integer(), nullable=True),
    sa.Column('next_review_date', sa.DateTime(timezone=True), nullable=True),
    sa.Column('last_reviewed_at', sa.DateTime(timezone=True), nullable=True),
    sa.Column('source', sa.String(), nullable=True),
    sa.Column('tags', sa.JSON(), nullable=True),
    sa.Column('notes', sa.Text(), nullable=True),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
    sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_vocabulary_items_language'), 'vocabulary_items', ['language'], unique=False)
    op.create_index(op.f('ix_vocabulary_items_next_review_date'), 'vocabulary_items', ['next_review_date'], unique=False)
    op.create_index(op.f('ix_vocabulary_items_user_id'), 'vocabulary_items', ['user_id'], unique=False)
    
    # Create vocabulary reviews table
    op.create_table('vocabulary_reviews',
    sa.Column('id', sa.String(), nullable=False),
    sa.Column('user_id', sa.String(), nullable=False),
    sa.Column('vocabulary_id', sa.String(), nullable=False),
    sa.Column('was_correct', sa.Boolean(), nullable=False),
    sa.Column('confidence_level', sa.Integer(), nullable=True),
    sa.Column('time_taken_seconds', sa.Integer(), nullable=True),
    sa.Column('review_type', sa.String(), nullable=True),
    sa.Column('previous_mastery_level', sa.Integer(), nullable=True),
    sa.Column('new_mastery_level', sa.Integer(), nullable=True),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['vocabulary_id'], ['vocabulary_items.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_vocabulary_reviews_created_at'), 'vocabulary_reviews', ['created_at'], unique=False)
    op.create_index(op.f('ix_vocabulary_reviews_user_id'), 'vocabulary_reviews', ['user_id'], unique=False)
    op.create_index(op.f('ix_vocabulary_reviews_vocabulary_id'), 'vocabulary_reviews', ['vocabulary_id'], unique=False)


def downgrade() -> None:
    # Drop vocabulary reviews table
    op.drop_index(op.f('ix_vocabulary_reviews_vocabulary_id'), table_name='vocabulary_reviews')
    op.drop_index(op.f('ix_vocabulary_reviews_user_id'), table_name='vocabulary_reviews')
    op.drop_index(op.f('ix_vocabulary_reviews_created_at'), table_name='vocabulary_reviews')
    op.drop_table('vocabulary_reviews')
    
    # Drop vocabulary items table
    op.drop_index(op.f('ix_vocabulary_items_user_id'), table_name='vocabulary_items')
    op.drop_index(op.f('ix_vocabulary_items_next_review_date'), table_name='vocabulary_items')
    op.drop_index(op.f('ix_vocabulary_items_language'), table_name='vocabulary_items')
    op.drop_table('vocabulary_items')
    
    # Drop user preferences table
    op.drop_index(op.f('ix_user_preferences_user_id'), table_name='user_preferences')
    op.drop_table('user_preferences')
