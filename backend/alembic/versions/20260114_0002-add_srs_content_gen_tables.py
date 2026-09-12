"""Database migration: Add spaced repetition and content generation tables"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSON


# revision identifiers
revision = '20260114_0002'
down_revision = '20260114_0001'
branch_labels = None
depends_on = None


def upgrade():
    # Create review_items table
    op.create_table(
        'review_items',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('user_id', sa.String(), nullable=False),
        sa.Column('language', sa.String(10), nullable=False),
        sa.Column('item_type', sa.String(50), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('translation', sa.Text(), nullable=False),
        sa.Column('context', sa.Text(), nullable=True),
        sa.Column('metadata', JSON, nullable=True),
        sa.Column('ease_factor', sa.Float(), nullable=False, default=2.5),
        sa.Column('interval', sa.Integer(), nullable=False, default=1),
        sa.Column('next_review', sa.DateTime(), nullable=False),
        sa.Column('last_review', sa.DateTime(), nullable=True),
        sa.Column('review_count', sa.Integer(), nullable=False, default=0),
        sa.Column('consecutive_correct', sa.Integer(), nullable=False, default=0),
        sa.Column('consecutive_incorrect', sa.Integer(), nullable=False, default=0),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE')
    )

    # Indexes for review_items
    op.create_index('ix_review_items_user_id', 'review_items', ['user_id'])
    op.create_index('ix_review_items_language', 'review_items', ['language'])
    op.create_index('ix_review_items_next_review', 'review_items', ['next_review'])
    op.create_index('ix_review_items_user_language', 'review_items', ['user_id', 'language'])

    # Create review_results table
    op.create_table(
        'review_results',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('review_item_id', sa.String(), nullable=False),
        sa.Column('user_id', sa.String(), nullable=False),
        sa.Column('quality', sa.Integer(), nullable=False),
        sa.Column('time_spent_seconds', sa.Integer(), nullable=False),
        sa.Column('reviewed_at', sa.DateTime(), nullable=False),
        sa.Column('interval_after', sa.Integer(), nullable=False),
        sa.Column('ease_factor_after', sa.Float(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['review_item_id'], ['review_items.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE')
    )

    # Indexes for review_results
    op.create_index('ix_review_results_review_item_id', 'review_results', ['review_item_id'])
    op.create_index('ix_review_results_user_id', 'review_results', ['user_id'])
    op.create_index('ix_review_results_reviewed_at', 'review_results', ['reviewed_at'])

    # Create daily_challenges table
    op.create_table(
        'daily_challenges',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('user_id', sa.String(), nullable=False),
        sa.Column('language', sa.String(10), nullable=False),
        sa.Column('title', sa.String(200), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('difficulty', sa.String(20), nullable=False),
        sa.Column('challenge_data', JSON, nullable=False),
        sa.Column('generated_at', sa.DateTime(), nullable=False),
        sa.Column('expires_at', sa.DateTime(), nullable=False),
        sa.Column('completed_at', sa.DateTime(), nullable=True),
        sa.Column('score', sa.Integer(), nullable=True),
        sa.Column('time_spent_seconds', sa.Integer(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE')
    )

    # Indexes for daily_challenges
    op.create_index('ix_daily_challenges_user_id', 'daily_challenges', ['user_id'])
    op.create_index('ix_daily_challenges_expires_at', 'daily_challenges', ['expires_at'])
    op.create_index('ix_daily_challenges_user_language', 'daily_challenges', ['user_id', 'language'])

    # Create generated_lessons table
    op.create_table(
        'generated_lessons',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('user_id', sa.String(), nullable=False),
        sa.Column('language', sa.String(10), nullable=False),
        sa.Column('title', sa.String(200), nullable=False),
        sa.Column('topic', sa.String(100), nullable=True),
        sa.Column('difficulty', sa.String(20), nullable=False),
        sa.Column('lesson_data', JSON, nullable=False),
        sa.Column('focus_skills', JSON, nullable=True),
        sa.Column('included_reviews', JSON, nullable=True),
        sa.Column('generated_at', sa.DateTime(), nullable=False),
        sa.Column('started_at', sa.DateTime(), nullable=True),
        sa.Column('completed_at', sa.DateTime(), nullable=True),
        sa.Column('progress_percent', sa.Integer(), nullable=False, default=0),
        sa.Column('score', sa.Integer(), nullable=True),
        sa.Column('time_spent_seconds', sa.Integer(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE')
    )

    # Indexes for generated_lessons
    op.create_index('ix_generated_lessons_user_id', 'generated_lessons', ['user_id'])
    op.create_index('ix_generated_lessons_generated_at', 'generated_lessons', ['generated_at'])
    op.create_index('ix_generated_lessons_user_language', 'generated_lessons', ['user_id', 'language'])


def downgrade():
    # Drop tables in reverse order
    op.drop_index('ix_generated_lessons_user_language', 'generated_lessons')
    op.drop_index('ix_generated_lessons_generated_at', 'generated_lessons')
    op.drop_index('ix_generated_lessons_user_id', 'generated_lessons')
    op.drop_table('generated_lessons')

    op.drop_index('ix_daily_challenges_user_language', 'daily_challenges')
    op.drop_index('ix_daily_challenges_expires_at', 'daily_challenges')
    op.drop_index('ix_daily_challenges_user_id', 'daily_challenges')
    op.drop_table('daily_challenges')

    op.drop_index('ix_review_results_reviewed_at', 'review_results')
    op.drop_index('ix_review_results_user_id', 'review_results')
    op.drop_index('ix_review_results_review_item_id', 'review_results')
    op.drop_table('review_results')

    op.drop_index('ix_review_items_user_language', 'review_items')
    op.drop_index('ix_review_items_next_review', 'review_items')
    op.drop_index('ix_review_items_language', 'review_items')
    op.drop_index('ix_review_items_user_id', 'review_items')
    op.drop_table('review_items')
