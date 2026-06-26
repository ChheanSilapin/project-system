"""fix developers.user_id unique by recreating FK and index

Revision ID: 4d5e6f7a8b9c
Revises: 3c7d8e9f0a1b
Create Date: 2025-09-03 17:10:00.000000

"""
from typing import Sequence, Union, List

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "4d5e6f7a8b9c"
down_revision: Union[str, Sequence[str], None] = "3c7d8e9f0a1b"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    insp = sa.inspect(bind)

    # 1) Drop FK on developers.user_id (if present)
    fk_name = None
    try:
        for fk in insp.get_foreign_keys("developers"):
            cols = [c.lower() for c in fk.get("constrained_columns") or []]
            if cols == ["user_id"]:
                fk_name = fk.get("name")
                break
    except Exception:
        fk_name = None
    if fk_name:
        try:
            op.drop_constraint(fk_name, "developers", type_="foreignkey")
        except Exception:
            pass

    # 2) Drop UNIQUE index on user_id (MySQL implements unique constraints as indexes)
    try:
        for idx in insp.get_indexes("developers"):
            cols = [c.lower() for c in idx.get("column_names") or []]
            if idx.get("unique") and cols == ["user_id"]:
                name = idx.get("name")
                if name:
                    try:
                        op.drop_index(name, table_name="developers")
                    except Exception:
                        pass
    except Exception:
        pass

    # 3) Create a non-unique index on user_id if none exists
    existing_index = None
    try:
        for idx in insp.get_indexes("developers"):
            cols = [c.lower() for c in idx.get("column_names") or []]
            if cols == ["user_id"] and not idx.get("unique"):
                existing_index = idx.get("name")
                break
    except Exception:
        existing_index = None
    if not existing_index:
        op.create_index("ix_developers_user_id", "developers", ["user_id"], unique=False)

    # 4) Recreate FK (ondelete CASCADE)
    try:
        op.create_foreign_key(
            fk_name or "fk_developers_user_id_users",
            "developers",
            "users",
            ["user_id"],
            ["id"],
            ondelete="CASCADE",
        )
    except Exception:
        pass


def downgrade() -> None:
    # Best-effort reverse: drop FK, drop non-unique index, recreate unique index
    try:
        op.drop_constraint("fk_developers_user_id_users", "developers", type_="foreignkey")
    except Exception:
        pass
    try:
        op.drop_index("ix_developers_user_id", table_name="developers")
    except Exception:
        pass
    # Recreate a unique index named 'user_id'
    try:
        op.create_index("user_id", "developers", ["user_id"], unique=True)
    except Exception:
        pass
    # Recreate FK with a generic name
    try:
        op.create_foreign_key(
            "developers_ibfk_1",
            "developers",
            "users",
            ["user_id"],
            ["id"],
            ondelete="CASCADE",
        )
    except Exception:
        pass

