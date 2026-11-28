"""add email verification fields to users

Revision ID: a9e2c4b7d1f3
Revises: f3a1c7e9b2d4
Create Date: 2026-11-28 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a9e2c4b7d1f3'
down_revision: Union[str, Sequence[str], None] = 'f3a1c7e9b2d4'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    from sqlalchemy import inspect

    columns = [c['name'] for c in inspect(op.get_bind()).get_columns('users')]

    if 'email_verified_at' not in columns:
        op.add_column('users', sa.Column('email_verified_at', sa.DateTime(timezone=True), nullable=True))
        # Accounts created before this feature are grandfathered in as verified,
        # so nobody gets locked out. Only new sign-ups must verify.
        op.execute("UPDATE users SET email_verified_at = COALESCE(created_at, NOW())")

    if 'email_verification_token_hash' not in columns:
        op.add_column('users', sa.Column('email_verification_token_hash', sa.String(length=64), nullable=True))
        op.create_index(
            'ix_users_email_verification_token_hash', 'users', ['email_verification_token_hash'], unique=False
        )

    if 'email_verification_expiry' not in columns:
        op.add_column('users', sa.Column('email_verification_expiry', sa.DateTime(timezone=True), nullable=True))

    if 'email_verification_sent_at' not in columns:
        op.add_column('users', sa.Column('email_verification_sent_at', sa.DateTime(timezone=True), nullable=True))


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index('ix_users_email_verification_token_hash', table_name='users')
    op.drop_column('users', 'email_verification_sent_at')
    op.drop_column('users', 'email_verification_expiry')
    op.drop_column('users', 'email_verification_token_hash')
    op.drop_column('users', 'email_verified_at')
