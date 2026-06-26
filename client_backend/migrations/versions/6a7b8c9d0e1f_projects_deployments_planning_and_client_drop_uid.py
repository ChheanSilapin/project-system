"""projects: add deployments + planning_url + updated_at, indexes, check; clients: drop user_id

Revision ID: 6a7b8c9d0e1f
Revises: 5e6f7a8b9c0d
Create Date: 2025-09-10 10:30:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "6a7b8c9d0e1f"
down_revision: Union[str, Sequence[str], None] = "5e6f7a8b9c0d"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    insp = sa.inspect(bind)
    dialect = bind.dialect.name

    # --- projects table changes ---
    project_cols = {c["name"] for c in insp.get_columns("projects")}
    with op.batch_alter_table("projects") as batch_op:
        # Add columns only if missing
        if "deployments" not in project_cols:
            batch_op.add_column(sa.Column("deployments", sa.JSON(), nullable=True))
        if "planning_url" not in project_cols:
            batch_op.add_column(sa.Column("planning_url", sa.String(length=500), nullable=True))
        if "updated_at" not in project_cols:
            batch_op.add_column(
                sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False)
            )

        # Drop legacy URL/JSON columns only if they exist
        for col in ("project_link", "repo_link", "host_link", "frontend_url", "backend_url", "file_features"):
            if col in project_cols:
                batch_op.drop_column(col)

        # Add check constraint for dates order (skip on MySQL to avoid errors)
        if dialect != "mysql":
            try:
                batch_op.create_check_constraint(
                    "ck_projects_dates_order",
                    "(start_at IS NULL OR done_at IS NULL OR start_at <= done_at)",
                )
            except Exception:
                pass

    # Create useful indexes (ignore if already exist)
    existing_indexes = {ix["name"] for ix in insp.get_indexes("projects")}
    if "ix_projects_client_id" not in existing_indexes:
        try:
            op.create_index("ix_projects_client_id", "projects", ["client_id"], unique=False)
        except Exception:
            pass
    if "ix_projects_start_at" not in existing_indexes:
        try:
            op.create_index("ix_projects_start_at", "projects", ["start_at"], unique=False)
        except Exception:
            pass
    if "ix_projects_done_at" not in existing_indexes:
        try:
            op.create_index("ix_projects_done_at", "projects", ["done_at"], unique=False)
        except Exception:
            pass
    if "ix_projects_on_server" not in existing_indexes:
        try:
            op.create_index("ix_projects_on_server", "projects", ["on_server"], unique=False)
        except Exception:
            pass

    # Ensure FK projects.client_id ON DELETE SET NULL
    fks = insp.get_foreign_keys("projects")
    fk_names = {fk.get("name") for fk in fks}
    # Drop any FK on client_id to recreate with SET NULL
    with op.batch_alter_table("projects") as batch_op:
        for fk in fks:
            if fk.get("referred_table") == "clients" and fk.get("constrained_columns") == ["client_id"]:
                try:
                    if fk.get("name"):
                        batch_op.drop_constraint(fk["name"], type_="foreignkey")
                except Exception:
                    pass
    # Recreate FK if not already present
    try:
        op.create_foreign_key(
            "fk_projects_client_id_clients",
            source_table="projects",
            referent_table="clients",
            local_cols=["client_id"],
            remote_cols=["id"],
            ondelete="SET NULL",
        )
    except Exception:
        pass

    # --- clients table changes ---
    client_cols = {c["name"] for c in insp.get_columns("clients")}
    if "user_id" in client_cols:
        with op.batch_alter_table("clients") as batch_op:
            # Drop FK by inspecting actual name
            for fk in insp.get_foreign_keys("clients"):
                if fk.get("constrained_columns") == ["user_id"]:
                    try:
                        if fk.get("name"):
                            batch_op.drop_constraint(fk["name"], type_="foreignkey")
                    except Exception:
                        pass
            # Drop any related index by name if present
            for ix in insp.get_indexes("clients"):
                if ix.get("name") == "ix_clients_user_id":
                    try:
                        batch_op.drop_index("ix_clients_user_id")
                    except Exception:
                        pass
            # Finally drop the column
            batch_op.drop_column("user_id")


def downgrade() -> None:
    # --- clients table rollback ---
    try:
        with op.batch_alter_table("clients") as batch_op:
            try:
                batch_op.add_column(sa.Column("user_id", sa.Integer(), nullable=True))
            except Exception:
                pass
            try:
                batch_op.create_index("ix_clients_user_id", ["user_id"], unique=False)
            except Exception:
                pass
            try:
                batch_op.create_foreign_key("fk_clients_user_id_users", "users", ["user_id"], ["id"], ondelete="CASCADE")
            except Exception:
                pass
    except Exception:
        pass

    # --- projects table rollback ---
    # Best-effort drop FK and recreate without ondelete (behavior may vary)
    try:
        with op.batch_alter_table("projects") as batch_op:
            try:
                batch_op.drop_constraint("fk_projects_client_id_clients", type_="foreignkey")
            except Exception:
                pass
    except Exception:
        pass
    try:
        op.create_foreign_key(
            "fk_projects_client_id_clients",
            source_table="projects",
            referent_table="clients",
            local_cols=["client_id"],
            remote_cols=["id"],
        )
    except Exception:
        pass

    # Drop indexes created
    for idx in ("ix_projects_client_id", "ix_projects_start_at", "ix_projects_done_at", "ix_projects_on_server"):
        try:
            op.drop_index(idx, table_name="projects")
        except Exception:
            pass

    # Drop check constraint
    try:
        with op.batch_alter_table("projects") as batch_op:
            batch_op.drop_constraint("ck_projects_dates_order", type_="check")
    except Exception:
        pass

    # Drop new columns and re-add legacy ones for compatibility
    with op.batch_alter_table("projects") as batch_op:
        try:
            batch_op.drop_column("planning_url")
        except Exception:
            pass
        try:
            batch_op.drop_column("deployments")
        except Exception:
            pass
        try:
            batch_op.drop_column("updated_at")
        except Exception:
            pass
        # Legacy columns (added back as nullable)
        for col, type_ in (
            ("project_link", sa.String(length=500)),
            ("host_link", sa.String(length=500)),
            ("frontend_url", sa.String(length=500)),
            ("backend_url", sa.String(length=500)),
            ("file_features", sa.JSON()),
        ):
            try:
                batch_op.add_column(sa.Column(col, type_, nullable=True))
            except Exception:
                pass
