"""Drop projects.deployments and projects.planning_url

Revision ID: b2c3d4e5f6a7
Revises: a1b2c3d4e5f6
Create Date: 2025-09-12 12:30:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "b2c3d4e5f6a7"
down_revision: Union[str, Sequence[str], None] = "a1b2c3d4e5f6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    insp = sa.inspect(bind)
    cols = {c["name"] for c in insp.get_columns("projects")}
    with op.batch_alter_table("projects") as batch_op:
        if "deployments" in cols:
            try:
                batch_op.drop_column("deployments")
            except Exception:
                pass
        if "planning_url" in cols:
            try:
                batch_op.drop_column("planning_url")
            except Exception:
                pass


def downgrade() -> None:
    # Re-add columns as nullable for compatibility
    try:
        with op.batch_alter_table("projects") as batch_op:
            try:
                batch_op.add_column(sa.Column("deployments", sa.JSON(), nullable=True))
            except Exception:
                pass
            try:
                batch_op.add_column(sa.Column("planning_url", sa.String(length=500), nullable=True))
            except Exception:
                pass
    except Exception:
        pass

