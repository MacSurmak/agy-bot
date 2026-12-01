"""Add 3NF ssh_identities table and remote_hosts capability/RTK columns."""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0007_ssh_identities_and_host_capabilities"
down_revision: str | None = "0006_dbus_socket_in_profile_run"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "ssh_identities",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("slug", sa.String(length=64), unique=True, nullable=False),
        sa.Column("username", sa.String(length=128), nullable=False),
        sa.Column("private_key_path", sa.Text(), nullable=False),
        sa.Column("default_sudo_password_enc", sa.LargeBinary(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.add_column(
        "remote_hosts",
        sa.Column(
            "identity_id",
            sa.Integer(),
            sa.ForeignKey("ssh_identities.id", ondelete="RESTRICT"),
            nullable=True,
        ),
    )
    op.add_column(
        "remote_hosts",
        sa.Column("sudo_password_override_enc", sa.LargeBinary(), nullable=True),
    )
    op.add_column(
        "remote_hosts",
        sa.Column(
            "sudo_auto_approve",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("false"),
        ),
    )
    op.add_column(
        "remote_hosts",
        sa.Column(
            "privilege_mode",
            sa.String(length=32),
            nullable=False,
            server_default=sa.text("'sudo_password'"),
        ),
    )
    op.add_column(
        "remote_hosts",
        sa.Column(
            "arch",
            sa.String(length=32),
            nullable=False,
            server_default=sa.text("'x86_64'"),
        ),
    )
    op.add_column(
        "remote_hosts",
        sa.Column(
            "rtk_policy",
            sa.String(length=32),
            nullable=False,
            server_default=sa.text("'managed'"),
        ),
    )
    op.add_column(
        "remote_hosts",
        sa.Column("rtk_version", sa.String(length=64), nullable=True),
    )
    op.add_column(
        "remote_hosts",
        sa.Column("rtk_checked_at", sa.DateTime(timezone=True), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("remote_hosts", "rtk_checked_at")
    op.drop_column("remote_hosts", "rtk_version")
    op.drop_column("remote_hosts", "rtk_policy")
    op.drop_column("remote_hosts", "arch")
    op.drop_column("remote_hosts", "privilege_mode")
    op.drop_column("remote_hosts", "sudo_auto_approve")
    op.drop_column("remote_hosts", "sudo_password_override_enc")
    op.drop_column("remote_hosts", "identity_id")
    op.drop_table("ssh_identities")
