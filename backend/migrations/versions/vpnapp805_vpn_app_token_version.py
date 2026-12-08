"""duoc-CR-805 — cot `app_token_version` cho `tab_vpn_remote_user` (ERP tra loi thang app nhan vien VPN).

Revision ID: vpnapp805
Revises: vpnpwd805
Create Date: 2026-12-08

upgrade: them 1 cot so, mac dinh 0. downgrade: bo cot. Viet tay, khong autogenerate.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "vpnapp805"
down_revision: Union[str, None] = "vpnpwd805"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("tab_vpn_remote_user",
                  sa.Column("app_token_version", sa.Integer(), nullable=False, server_default="0"))


def downgrade() -> None:
    op.drop_column("tab_vpn_remote_user", "app_token_version")
