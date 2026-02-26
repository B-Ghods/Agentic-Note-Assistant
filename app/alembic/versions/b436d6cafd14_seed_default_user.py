"""seed_default_user

Revision ID: b436d6cafd14
Revises: 2f51fb5f6fb4
Create Date: 2026-02-24 18:13:54.034008

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b436d6cafd14'
down_revision: Union[str, Sequence[str], None] = '2f51fb5f6fb4'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Seed default user (id=1) required by placeholder auth."""
    op.execute(
        """
        INSERT INTO users (id, username) VALUES (1, 'default')
        ON CONFLICT (id) DO NOTHING
        """
    )


def downgrade() -> None:
    """Remove default user. May fail if notes/tags reference it."""
    op.execute("DELETE FROM users WHERE id = 1")
