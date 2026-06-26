"""Add project_components and component_assignments; add projects.status

Revision ID: a1b2c3d4e5f6
Revises: 6a7b8c9d0e1f
Create Date: 2025-09-12 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "a1b2c3d4e5f6"
down_revision: Union[str, Sequence[str], None] = "9a0b1c2d3e4f"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _table_exists(insp: sa.engine.reflection.Inspector, name: str) -> bool:
    try:
        return name in insp.get_table_names()
    except Exception:
        return False


def upgrade() -> None:
    bind = op.get_bind()
    insp = sa.inspect(bind)

    # --- projects: add status column (nullable) ---
    project_cols = {c["name"] for c in insp.get_columns("projects")}
    if "status" not in project_cols:
        with op.batch_alter_table("projects") as batch_op:
            batch_op.add_column(sa.Column("status", sa.String(length=20), nullable=True))

    # --- project_components table ---
    if not _table_exists(insp, "project_components"):
        op.create_table(
            "project_components",
            sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
            sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
            sa.Column("key", sa.String(length=32), nullable=False),
            sa.Column("repo_url", sa.String(length=500), nullable=True),
            sa.Column("app_url", sa.String(length=500), nullable=True),
            sa.Column("plan_url", sa.String(length=500), nullable=True),
            sa.Column("start_at", sa.Date(), nullable=True),
            sa.Column("completed_at", sa.Date(), nullable=True),
            sa.Column("hosting_provider", sa.String(length=50), nullable=True),
            sa.Column("server_url", sa.String(length=500), nullable=True),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.UniqueConstraint("project_id", "key", name="uq_component_key_per_project"),
        )
        # Indexes
        try:
            op.create_index("ix_project_components_project_id", "project_components", ["project_id"], unique=False)
        except Exception:
            pass
        try:
            op.create_index("ix_project_components_start_at", "project_components", ["start_at"], unique=False)
        except Exception:
            pass
        try:
            op.create_index("ix_project_components_completed_at", "project_components", ["completed_at"], unique=False)
        except Exception:
            pass

    # --- component_assignments table ---
    if not _table_exists(insp, "component_assignments"):
        op.create_table(
            "component_assignments",
            sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
            sa.Column("component_id", sa.Integer(), sa.ForeignKey("project_components.id", ondelete="CASCADE"), nullable=False),
            sa.Column("developer_id", sa.Integer(), sa.ForeignKey("developers.id", ondelete="CASCADE"), nullable=False),
            sa.UniqueConstraint("component_id", "developer_id", name="uq_component_developer"),
        )


def downgrade() -> None:
    # Drop component_assignments
    try:
        op.drop_table("component_assignments")
    except Exception:
        pass

    # Drop indexes and table project_components
    for idx in ("ix_project_components_project_id", "ix_project_components_start_at", "ix_project_components_completed_at"):
        try:
            op.drop_index(idx, table_name="project_components")
        except Exception:
            pass
    try:
        op.drop_table("project_components")
    except Exception:
        pass

    # Drop status column from projects
    try:
        with op.batch_alter_table("projects") as batch_op:
            batch_op.drop_column("status")
    except Exception:
        pass
