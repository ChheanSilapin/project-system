"""add roles columns and user token_version; adjust description types

Revision ID: 7a9e1f2c3b4d
Revises: 3f2c1a4b7e8d
Create Date: 2025-09-03 14:15:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect


# revision identifiers, used by Alembic.
revision = '7a9e1f2c3b4d'
down_revision = '3f2c1a4b7e8d'
branch_labels = None
depends_on = None


def column_names(conn, table: str) -> set[str]:
    insp = inspect(conn)
    return {c['name'] for c in insp.get_columns(table)}


def upgrade() -> None:
    bind = op.get_bind()
    cols_roles = column_names(bind, 'roles')
    if 'description' not in cols_roles:
        op.add_column('roles', sa.Column('description', sa.Text(), nullable=True))
    if 'type' not in cols_roles:
        op.add_column('roles', sa.Column('type', sa.String(length=50), nullable=True))
    if 'created_at' not in cols_roles:
        op.add_column('roles', sa.Column('created_at', sa.DateTime(timezone=True), nullable=True, server_default=sa.text('CURRENT_TIMESTAMP')))
    if 'updated_at' not in cols_roles:
        # Note: ON UPDATE CURRENT_TIMESTAMP is dialect specific; keep server_default only
        op.add_column('roles', sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True, server_default=sa.text('CURRENT_TIMESTAMP')))

    cols_users = column_names(bind, 'users')
    if 'token_version' not in cols_users:
        op.add_column('users', sa.Column('token_version', sa.Integer(), nullable=False, server_default=sa.text('0')))
        # Drop server_default after backfill so future inserts rely on ORM default
        op.alter_column('users', 'token_version', server_default=None)

    # Ensure description columns use TEXT for potentially large content (MySQL)
    # Apply cautiously only if the column exists
    cols_perms = column_names(bind, 'permissions')
    if 'description' in cols_perms:
        try:
            op.alter_column('permissions', 'description', type_=sa.Text())
        except Exception:
            pass
    cols_clients = column_names(bind, 'clients')
    if 'description' in cols_clients:
        try:
            op.alter_column('clients', 'description', type_=sa.Text())
        except Exception:
            pass
    cols_devs = column_names(bind, 'developers')
    if 'description' in cols_devs:
        try:
            op.alter_column('developers', 'description', type_=sa.Text())
        except Exception:
            pass


def downgrade() -> None:
    # Best-effort downgrade: do not drop columns that may contain data.
    # If needed, you can implement explicit drops here.
    pass

