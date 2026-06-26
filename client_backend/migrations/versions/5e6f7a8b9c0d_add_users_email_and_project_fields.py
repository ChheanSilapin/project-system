"""add users.email; add projects.description, user_id, created_at

Revision ID: 5e6f7a8b9c0d
Revises: 4d5e6f7a8b9c
Create Date: 2025-09-03 17:35:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "5e6f7a8b9c0d"
down_revision: Union[str, Sequence[str], None] = "4d5e6f7a8b9c"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    insp = sa.inspect(bind)

    # users.email (nullable, unique)
    user_cols = {c["name"] for c in insp.get_columns("users")}
    with op.batch_alter_table("users") as batch_op:
        if "email" not in user_cols:
            batch_op.add_column(sa.Column("email", sa.String(length=150), nullable=True))
        # Ensure unique constraint or unique index on email
        existing_uniques = {uc.get("name") for uc in insp.get_unique_constraints("users")}
        has_unique_idx = any(
            (ix.get("unique") and [c.lower() for c in (ix.get("column_names") or [])] == ["email"]) for ix in insp.get_indexes("users")
        )
        if "uq_users_email" not in (existing_uniques or set()) and not has_unique_idx:
            try:
                batch_op.create_unique_constraint("uq_users_email", ["email"])
            except Exception:
                # On MySQL this may already exist as a unique index
                pass

    # projects: description, user_id, created_at
    proj_cols = {c["name"] for c in insp.get_columns("projects")}
    with op.batch_alter_table("projects") as batch_op:
        if "description" not in proj_cols:
            batch_op.add_column(sa.Column("description", sa.Text(), nullable=True))
        if "user_id" not in proj_cols:
            batch_op.add_column(sa.Column("user_id", sa.Integer(), nullable=True))
        if "created_at" not in proj_cols:
            batch_op.add_column(sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False))
        # FK projects.user_id -> users.id (SET NULL)
        fk_exists = False
        for fk in insp.get_foreign_keys("projects"):
            if fk.get("constrained_columns") == ["user_id"] and fk.get("referred_table") == "users":
                fk_exists = True
                break
        if not fk_exists and "user_id" in proj_cols:
            try:
                batch_op.create_foreign_key("fk_projects_user_id_users", "users", ["user_id"], ["id"], ondelete="SET NULL")
            except Exception:
                pass
        # Index on user_id
        existing_idx = {ix.get("name") for ix in insp.get_indexes("projects")}
        if "ix_projects_user_id" not in (existing_idx or set()) and "user_id" in proj_cols:
            try:
                batch_op.create_index("ix_projects_user_id", ["user_id"], unique=False)
            except Exception:
                pass


def downgrade() -> None:
    bind = op.get_bind()
    insp = sa.inspect(bind)

    with op.batch_alter_table("projects") as batch_op:
        existing_idx = {ix.get("name") for ix in insp.get_indexes("projects")}
        if "ix_projects_user_id" in existing_idx:
            try:
                batch_op.drop_index("ix_projects_user_id")
            except Exception:
                pass
        for fk in insp.get_foreign_keys("projects"):
            if fk.get("constrained_columns") == ["user_id"] and fk.get("referred_table") == "users":
                try:
                    if fk.get("name"):
                        batch_op.drop_constraint(fk["name"], type_="foreignkey")
                except Exception:
                    pass
        proj_cols = {c["name"] for c in insp.get_columns("projects")}
        if "created_at" in proj_cols:
            batch_op.drop_column("created_at")
        if "user_id" in proj_cols:
            batch_op.drop_column("user_id")
        if "description" in proj_cols:
            batch_op.drop_column("description")

    with op.batch_alter_table("users") as batch_op:
        # Drop unique on email if exists
        existing_uniques = {uc.get("name") for uc in insp.get_unique_constraints("users")}
        if "uq_users_email" in (existing_uniques or set()):
            try:
                batch_op.drop_constraint("uq_users_email", type_="unique")
            except Exception:
                pass
        user_cols = {c["name"] for c in insp.get_columns("users")}
        if "email" in user_cols:
            try:
                batch_op.drop_column("email")
            except Exception:
                pass
