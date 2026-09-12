"""Add the lesson table omitted from the migration history."""
from alembic import op
import sqlalchemy as sa

revision = '20260911_0001'
down_revision = '20260119_1430'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('lessons',
    sa.Column('id', sa.String(), nullable=False),
    sa.Column('user_id', sa.String(), nullable=False),
    sa.Column('language', sa.String(), nullable=False),
    sa.Column('difficulty', sa.String(), nullable=False),
    sa.Column('title', sa.String(), nullable=False),
    sa.Column('content', sa.Text(), nullable=False),
    sa.Column('exercises', sa.JSON(), nullable=True),
    sa.Column('lesson_metadata', sa.JSON(), nullable=True),
    sa.Column('created_at', sa.DateTime(), nullable=True),
    sa.Column('completed_at', sa.DateTime(), nullable=True),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
    sa.PrimaryKeyConstraint('id')
    )


def downgrade():
    op.drop_table('lessons')
