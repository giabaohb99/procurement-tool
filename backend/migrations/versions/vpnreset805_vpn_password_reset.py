"""duoc-CR-805 — bang `tab_vpn_password_reset` (Quen mat khau cua app nhan vien VPN tren ERP).

Revision ID: vpnreset805
Revises: vpnapp805
Create Date: 2026-12-08

upgrade: tao bang. downgrade: xoa bang. Viet tay, khong autogenerate.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "vpnreset805"
down_revision: Union[str, None] = "vpnapp805"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "tab_vpn_password_reset",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("remote_user_id", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("token_hash", sa.String(64), nullable=False, server_default=""),
        sa.Column("otp_hash", sa.String(64), nullable=False, server_default=""),
        sa.Column("otp_attempts", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("expires_at", sa.DateTime(), nullable=False),
        sa.Column("verified_at", sa.DateTime(), nullable=True),
        sa.Column("used_at", sa.DateTime(), nullable=True),
        sa.Column("requested_ip", sa.String(45), nullable=False, server_default=""),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("requested_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_tab_vpn_password_reset_remote_user_id", "tab_vpn_password_reset", ["remote_user_id"])
    op.create_index("ix_tab_vpn_password_reset_requested_ip", "tab_vpn_password_reset", ["requested_ip"])
    op.create_unique_constraint("uq_tab_vpn_password_reset_token_hash", "tab_vpn_password_reset", ["token_hash"])


def downgrade() -> None:
    op.drop_table("tab_vpn_password_reset")
