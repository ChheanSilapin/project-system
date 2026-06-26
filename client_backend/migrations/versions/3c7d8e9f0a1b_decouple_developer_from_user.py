"""decouple developer from user 1:1; add created_at

Revision ID: 3c7d8e9f0a1b
Revises: 7a9e1f2c3b4d
Create Date: 2025-09-03 16:45:00.000000

"""
from typing import Sequence, Union, List

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "3c7d8e9f0a1b"
down_revision: Union[str, Sequence[str], None] = "7a9e1f2c3b4d"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _drop_unique_on_user_id() -> None:
    """Drop any unique constraint or index on developers.user_id, regardless of name."""
    bind = op.get_bind()
    insp = sa.inspect(bind)

    # Try unique constraints
    try:
        ucs = insp.get_unique_constraints("developers")
    except Exception:
        ucs = []  # type: ignore[assignment]
    for uc in ucs:
        cols: List[str] = uc.get("column_names") or []
        if [c.lower() for c in cols] == ["user_id"]:
            name = uc.get("name")
            if name:
                try:
                    op.drop_constraint(name, "developers", type_="unique")
                except Exception:
                    pass

    # Try indexes (e.g., MySQL represents UNIQUE as indexes)
    try:
        idxs = insp.get_indexes("developers")
    except Exception:
        idxs = []  # type: ignore[assignment]
    for idx in idxs:
        cols = idx.get("column_names") or []
        unique = bool(idx.get("unique"))
        if unique and [c.lower() for c in cols] == ["user_id"]:
            name = idx.get("name")
            if name:
                try:
                    op.drop_index(name, table_name="developers")
                except Exception:
                    pass


def upgrade() -> None:
    # 1) Drop unique on developers.user_id (remove 1:1 linkage)
    _drop_unique_on_user_id()

    # 2) Add created_at timestamp if missing (idempotent for dev DBs)
    bind = op.get_bind()
    insp = sa.inspect(bind)
    cols = [c.get("name") for c in insp.get_columns("developers")]
    if "created_at" not in cols:
        op.add_column(
            "developers",
            sa.Column(
                "created_at",
                sa.DateTime(timezone=True),
                server_default=sa.func.now(),
                nullable=False,
            ),
        )


def downgrade() -> None:
    # Reverse of upgrade
    try:
        op.drop_column("developers", "created_at")
    except Exception:
        pass

    # Recreate a unique constraint on user_id (best-effort; name may differ from original)
    try:
        op.create_unique_constraint("uq_developers_user_id", "developers", ["user_id"])
    except Exception:
        pass
