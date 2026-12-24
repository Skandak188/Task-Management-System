
"""add email verification

Revision ID: b81258c382e1
Revises: f034c9b768ca
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "b81258c382e1"
down_revision: Union[str, Sequence[str], None] = "f034c9b768ca"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add email verification status.
    # Existing users will initially be marked unverified.
    op.add_column(
        "users",
        sa.Column(
            "is_email_verified",
            sa.Boolean(),
            nullable=False,
            server_default=sa.false()
        )
    )

    # Remove the temporary database default.
    op.alter_column(
        "users",
        "is_email_verified",
        server_default=None
    )

    # Create the email verification table.
    op.create_table(
        "email_verifications",

        sa.Column(
            "id",
            sa.Integer(),
            primary_key=True,
            nullable=False
        ),

        sa.Column(
            "user_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
            unique=True
        ),

        sa.Column(
            "code_hash",
            sa.String(length=64),
            nullable=False
        ),

        sa.Column(
            "expires_at",
            sa.DateTime(timezone=True),
            nullable=False
        ),

        sa.Column(
            "attempts",
            sa.Integer(),
            nullable=False
        ),

        sa.Column(
            "consumed_at",
            sa.DateTime(timezone=True),
            nullable=True
        ),

        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False
        ),
    )


def downgrade() -> None:
    op.drop_table("email_verifications")

    op.drop_column("users", "is_email_verified")
