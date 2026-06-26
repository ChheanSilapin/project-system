"""Add unique constraint on developers.full_name

Revision ID: 9a0b1c2d3e4f
Revises: 8d9e0f1a2b3c
Create Date: 2025-09-10 15:40:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "9a0b1c2d3e4f"
down_revision: Union[str, Sequence[str], None] = "8d9e0f1a2b3c"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    insp = sa.inspect(bind)

    # Check if a unique constraint or unique index already exists on full_name
    uniques = {uc.get("name"): uc for uc in insp.get_unique_constraints("developers")}
    has_unique_full_name = any(
        [c.lower() for c in (uc.get("column_names") or [])] == ["full_name"] for uc in uniques.values()
    )
    if not has_unique_full_name:
        # Also verify unique index doesn't already exist
        has_unique_index = any(
            (ix.get("unique") and [c.lower() for c in (ix.get("column_names") or [])] == ["full_name"]) for ix in insp.get_indexes("developers")
        )
        if not has_unique_index:
            # Pre-clean duplicates: for any duplicate full_name, keep the first by id and suffix others with " #<id>"
            dup_rows = bind.execute(
                sa.text(
                    "SELECT full_name FROM developers GROUP BY full_name HAVING COUNT(*) > 1"
                )
            ).fetchall()
            for (name,) in dup_rows:
                ids = [int(r[0]) for r in bind.execute(
                    sa.text("SELECT id FROM developers WHERE full_name = :name ORDER BY id"), {"name": name}
                ).fetchall()]
                # Skip first (keep as-is); rename the rest
                for did in ids[1:]:
                    newname = f"{name} #{did}"
                    if len(newname) > 150:
                        newname = newname[:150]
                    bind.execute(
                        sa.text("UPDATE developers SET full_name = :newname WHERE id = :id"),
                        {"newname": newname, "id": did},
                    )
            with op.batch_alter_table("developers") as batch_op:
                batch_op.create_unique_constraint("uq_developers_full_name", ["full_name"])


def downgrade() -> None:
    bind = op.get_bind()
    insp = sa.inspect(bind)
    unique_names = {uc.get("name") for uc in insp.get_unique_constraints("developers")}
    if "uq_developers_full_name" in unique_names:
        with op.batch_alter_table("developers") as batch_op:
            batch_op.drop_constraint("uq_developers_full_name", type_="unique")
