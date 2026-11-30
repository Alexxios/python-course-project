"""Read-only accounts and refresh token families, preserving existing sessions."""

import sqlalchemy as sa
from alembic import op

revision = "0002_auth_hardening"
down_revision = "0001_learning_platform"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("users") as batch:
        batch.drop_constraint("ck_user_role", type_="check")
        batch.create_check_constraint("ck_user_role", "role IN ('student', 'admin', 'readonly')")
    op.add_column("auth_sessions", sa.Column("family_id", sa.String(64), nullable=True))
    op.add_column("auth_sessions", sa.Column("revoked_at", sa.Integer(), nullable=True))
    # Existing token hashes are unique and already random; each session starts a family.
    op.execute(sa.text("UPDATE auth_sessions SET family_id = refresh_hash"))
    with op.batch_alter_table("auth_sessions") as batch:
        batch.alter_column("family_id", existing_type=sa.String(64), nullable=False)
        batch.create_index("ix_auth_sessions_family_id", ["family_id"])


def downgrade() -> None:
    # Do not silently grant write permissions when rolling back read-only accounts.
    connection = op.get_bind()
    if connection.scalar(sa.text("SELECT count(*) FROM users WHERE role = 'readonly'")):
        raise RuntimeError("Reassign read-only accounts explicitly before downgrading")
    with op.batch_alter_table("auth_sessions") as batch:
        batch.drop_index("ix_auth_sessions_family_id")
        batch.drop_column("revoked_at")
        batch.drop_column("family_id")
    with op.batch_alter_table("users") as batch:
        batch.drop_constraint("ck_user_role", type_="check")
        batch.create_check_constraint("ck_user_role", "role IN ('student', 'admin')")
