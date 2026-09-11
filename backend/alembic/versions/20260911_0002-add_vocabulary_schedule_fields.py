"""Add vocabulary scheduling fields present in the application model."""
from alembic import op
import sqlalchemy as sa

revision = '20260911_0002'
down_revision = '20260911_0001'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('vocabulary_progress', sa.Column('easiness_factor', sa.Float(), nullable=True))
    op.add_column('vocabulary_progress', sa.Column('interval_days', sa.Integer(), nullable=True))


def downgrade():
    op.drop_column('vocabulary_progress', 'interval_days')
    op.drop_column('vocabulary_progress', 'easiness_factor')
