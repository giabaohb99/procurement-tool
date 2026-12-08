"""duoc-CR-805 — cot `password_hash_enc` cho `tab_vpn_remote_user`: ma bam mat khau argon2 cua webvpn, ma hoa Fernet.

Revision ID: vpnpwd805
Revises: vpnpeer805
Create Date: 2026-12-08

Vi sao: anh Duoc 08/12/2026 "dong bo luon mk" — ngay ngat webvpn ERP tu kiem duoc mat khau cu, nhan vien dang nhap lai
bang mat khau dang dung. Mot chieu webvpn -> ERP, khong API nao tra cot nay.
upgrade: them 1 cot rong. downgrade: bo cot. Viet tay, khong autogenerate.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "vpnpwd805"
down_revision: Union[str, None] = "vpnpeer805"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("tab_vpn_remote_user",
                  sa.Column("password_hash_enc", sa.String(length=512), nullable=False, server_default=""))


def downgrade() -> None:
    op.drop_column("tab_vpn_remote_user", "password_hash_enc")
