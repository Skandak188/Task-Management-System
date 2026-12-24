"""restore pending registration and nullable user roles

Revision ID: c41a7d2e9b10
Revises: b81258c382e1

This migration also repairs databases where the earlier email-verification
migration had already removed registration_status and made role non-null.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "c41a7d2e9b10"
down_revision: Union[str, Sequence[str], None] = "b81258c382e1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    columns = {column["name"]: column for column in inspector.get_columns("users")}

    if "registration_status" not in columns:
        op.add_column(
            "users",
            sa.Column("registration_status", sa.String(length=20), nullable=False, server_default="pending"),
        )
        op.alter_column("users", "registration_status", server_default=None)

    role_column = columns.get("role")
    if role_column is not None and not role_column.get("nullable", True):
        op.alter_column("users", "role", existing_type=sa.String(length=30), nullable=True)


def downgrade() -> None:
    op.execute("UPDATE users SET role = 'developer' WHERE role IS NULL")
    op.alter_column("users", "role", existing_type=sa.String(length=30), nullable=False)
    inspector = sa.inspect(op.get_bind())
    columns = {column["name"] for column in inspector.get_columns("users")}
    if "registration_status" in columns:
        op.drop_column("users", "registration_status")
