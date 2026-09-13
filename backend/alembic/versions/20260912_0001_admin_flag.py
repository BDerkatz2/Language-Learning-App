"""Persist admin privileges with a safe default for existing users."""
from alembic import op
import sqlalchemy as sa

revision = "20260912_0001"
down_revision = "20260911_0002"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("users", sa.Column("is_admin", sa.Boolean(), nullable=False, server_default=sa.false()))


def downgrade():
    op.drop_column("users", "is_admin")
