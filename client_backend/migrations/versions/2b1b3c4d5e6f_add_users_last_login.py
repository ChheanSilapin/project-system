"""add users.last_login

Revision ID: 2b1b3c4d5e6f
Revises: d644902417dc
Create Date: 2025-09-01 10:40:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "2b1b3c4d5e6f"
down_revision: Union[str, Sequence[str], None] = "d644902417dc"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    insp = sa.inspect(bind)
    cols = {c["name"] for c in insp.get_columns("users")}
    if "last_login" not in cols:
        op.add_column(
            "users",
            sa.Column("last_login", sa.DateTime(timezone=True), nullable=True),
        )


def downgrade() -> None:
    bind = op.get_bind()
    insp = sa.inspect(bind)
    cols = {c["name"] for c in insp.get_columns("users")}
    if "last_login" in cols:
        op.drop_column("users", "last_login")

