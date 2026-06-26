"""Drop users.email and unique constraint/index (final removal)

Revision ID: 7c8d9e0f1a2b
Revises: 6a7b8c9d0e1f
Create Date: 2025-09-10 15:10:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "7c8d9e0f1a2b"
down_revision: Union[str, Sequence[str], None] = "6a7b8c9d0e1f"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    insp = sa.inspect(bind)

    cols = {c["name"] for c in insp.get_columns("users")}
    if "email" in cols:
        # Drop unique constraint or unique index referencing email
        uniques = {uc.get("name") for uc in insp.get_unique_constraints("users")}
        if "uq_users_email" in uniques:
            try:
                with op.batch_alter_table("users") as batch_op:
                    batch_op.drop_constraint("uq_users_email", type_="unique")
            except Exception:
                pass
        else:
            # Drop any unique index on email
            for ix in insp.get_indexes("users"):
                cols = [c.lower() for c in (ix.get("column_names") or [])]
                if ix.get("unique") and cols == ["email"]:
                    name = ix.get("name")
                    if name:
                        try:
                            with op.batch_alter_table("users") as batch_op:
                                batch_op.drop_index(name)
                        except Exception:
                            pass
        # Finally drop column
        with op.batch_alter_table("users") as batch_op:
            batch_op.drop_column("email")


def downgrade() -> None:
    bind = op.get_bind()
    insp = sa.inspect(bind)
    cols = {c["name"] for c in insp.get_columns("users")}
    if "email" not in cols:
        with op.batch_alter_table("users") as batch_op:
            batch_op.add_column(sa.Column("email", sa.String(length=150), nullable=True))
            # Recreate unique constraint
            try:
                batch_op.create_unique_constraint("uq_users_email", ["email"])
            except Exception:
                pass

