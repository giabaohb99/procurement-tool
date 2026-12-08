"""duoc-CR-805 — bang chup thiet bi NetBird `tab_vpn_peer` cho man Thiet bi (doc tu ERP, webvpn tat van xem duoc).

Revision ID: vpnpeer805
Revises: vpnorder805
Create Date: 2026-12-08

upgrade: chi TAO bang moi (may ghi, khong AuditMixin). downgrade: bo bang. Viet tay, khong autogenerate.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "vpnpeer805"
down_revision: Union[str, None] = "vpnorder805"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "tab_vpn_peer",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("peer_id", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("hostname", sa.String(length=255), nullable=False),
        sa.Column("ip", sa.String(length=45), nullable=False),
        sa.Column("connected", sa.Boolean(), nullable=False),
        sa.Column("is_server", sa.Boolean(), nullable=False),
        sa.Column("os", sa.String(length=100), nullable=False),
        sa.Column("version", sa.String(length=50), nullable=False),
        sa.Column("user_name", sa.String(length=255), nullable=False),
        sa.Column("user_email", sa.String(length=255), nullable=False),
        sa.Column("last_seen", sa.String(length=40), nullable=False),
        sa.Column("captured_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("peer_id"),
    )


def downgrade() -> None:
    op.drop_table("tab_vpn_peer")
