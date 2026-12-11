"""lowercase existing emails + add CHECK constraint

Revision ID: 0003_lowercase_existing_emails
Revises: 0002_renewal_trial_alerts
Create Date: 2026-12-11

Backfills any mixed-case email addresses stored before the schema-level
normaliser was added, then locks the column to lowercase-only values.
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0003_lowercase_existing_emails"
down_revision: str | None = "0002_renewal_trial_alerts"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("UPDATE users SET email = lower(email)")
    # SQLite does not support ADD CONSTRAINT — guard for the test suite.
    bind = op.get_bind()
    if bind.dialect.name != "sqlite":
        op.execute(
            "ALTER TABLE users ADD CONSTRAINT ck_users_email_lower CHECK (email = lower(email))"
        )


def downgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name != "sqlite":
        op.execute("ALTER TABLE users DROP CONSTRAINT ck_users_email_lower")
