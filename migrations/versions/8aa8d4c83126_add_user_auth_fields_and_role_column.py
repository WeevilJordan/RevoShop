"""add user auth fields and role column

Revision ID: 8aa8d4c83126
Revises: 
Create Date: 2026-12-19 22:01:34.396587

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '8aa8d4c83126'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.add_column(sa.Column('username', sa.String(length=80), nullable=True))
        batch_op.add_column(sa.Column('password_hash', sa.String(length=255), nullable=True))
        batch_op.add_column(
            sa.Column(
                'role',
                sa.String(length=30),
                nullable=False,
                server_default=sa.text("'customer'"),
            )
        )
        batch_op.alter_column(
            'name',
            existing_type=sa.VARCHAR(length=120),
            nullable=True,
        )


def downgrade():
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.drop_column('role')
        batch_op.drop_column('password_hash')
        batch_op.drop_column('username')
        batch_op.alter_column(
            'name',
            existing_type=sa.VARCHAR(length=120),
            nullable=False,
        )
