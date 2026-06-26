"""admin_only_user_creation_drop_email

Revision ID: 3f2c1a4b7e8d
Revises: 2b1b3c4d5e6f
Create Date: 2025-09-02 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect


# revision identifiers, used by Alembic.
revision = '3f2c1a4b7e8d'
down_revision = '2b1b3c4d5e6f'
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    insp = inspect(bind)
    cols = {col['name'] for col in insp.get_columns('users')}
    if 'email' in cols:
        op.drop_column('users', 'email')


def downgrade() -> None:
    # Best-effort restore of users.email (nullable to avoid data loss issues)
    bind = op.get_bind()
    insp = inspect(bind)
    cols = {col['name'] for col in insp.get_columns('users')}
    if 'email' not in cols:
        op.add_column('users', sa.Column('email', sa.String(length=150), nullable=True))
        op.create_unique_constraint('uq_users_email', 'users', ['email'])

