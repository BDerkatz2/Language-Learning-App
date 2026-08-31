"""Add gamification tables

Revision ID: 002
Revises: 601469ba83db
Create Date: 2026-01-07 01:10:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '002_gamification'
down_revision: Union[str, None] = '601469ba83db'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create gamification stats table
    op.create_table(
        'gamification_stats',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('user_id', sa.String(), nullable=False),
        sa.Column('level', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('total_xp', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('current_streak', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('longest_streak', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('last_login_date', sa.Date(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), onupdate=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id')
    )
    op.create_index('ix_gamification_stats_user_id', 'gamification_stats', ['user_id'])
    op.create_index('ix_gamification_stats_total_xp', 'gamification_stats', ['total_xp'])
    
    # Create XP transactions table for audit trail
    op.create_table(
        'xp_transactions',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('user_id', sa.String(), nullable=False),
        sa.Column('activity', sa.String(), nullable=False),
        sa.Column('xp_amount', sa.Integer(), nullable=False),
        sa.Column('activity_metadata', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_xp_transactions_user_id', 'xp_transactions', ['user_id'])
    op.create_index('ix_xp_transactions_created_at', 'xp_transactions', ['created_at'])


def downgrade() -> None:
    op.drop_index('ix_xp_transactions_created_at', 'xp_transactions')
    op.drop_index('ix_xp_transactions_user_id', 'xp_transactions')
    op.drop_table('xp_transactions')
    
    op.drop_index('ix_gamification_stats_total_xp', 'gamification_stats')
    op.drop_index('ix_gamification_stats_user_id', 'gamification_stats')
    op.drop_table('gamification_stats')
