"""duoc-CR-805 — chot thu tu su kien webvpn: them `remote_event_at` (DATETIME(6)) + `pushed_hash` cho 11 bang `tab_vpn_*`.

Revision ID: vpnorder805
Revises: vpnmirror805
Create Date: 2026-12-07

Vi sao (ra ma cua nhan webhook, loi chan so 2): webhook khong bao dam thu tu, lan gui lai cua su kien loi luon toi muon.
Moi dong guong nho moc `occurred_at` cua su kien da ap gan nhat, su kien cu hon bi bo qua; dong da xoa giu moc nen lenh
"cap quyen" cu toi sau lenh xoa khong lam dong song lai. `pushed_hash` (P5 dien) de nhan ra cau xac nhan cua webvpn cho
ban ERP da day, khong nham la xung dot.

upgrade: chi THEM 2 cot NULL / rong vao 11 bang, khong dung du lieu. downgrade: bo 2 cot.
Sinh bang autogenerate roi GOT chi con phan `tab_vpn_*`. Migration `vpnmirror805` da day len erp-v2 nen khong sua lai no.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import mysql

revision: str = "vpnorder805"
down_revision: Union[str, None] = "vpnmirror805"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('tab_vpn_access', sa.Column('remote_event_at', sa.DateTime().with_variant(mysql.DATETIME(fsp=6), 'mysql'), nullable=True))
    op.add_column('tab_vpn_access', sa.Column('pushed_hash', sa.String(length=64), nullable=False))
    op.add_column('tab_vpn_app_session', sa.Column('remote_event_at', sa.DateTime().with_variant(mysql.DATETIME(fsp=6), 'mysql'), nullable=True))
    op.add_column('tab_vpn_app_session', sa.Column('pushed_hash', sa.String(length=64), nullable=False))
    op.add_column('tab_vpn_blocked_ip', sa.Column('remote_event_at', sa.DateTime().with_variant(mysql.DATETIME(fsp=6), 'mysql'), nullable=True))
    op.add_column('tab_vpn_blocked_ip', sa.Column('pushed_hash', sa.String(length=64), nullable=False))
    op.add_column('tab_vpn_device', sa.Column('remote_event_at', sa.DateTime().with_variant(mysql.DATETIME(fsp=6), 'mysql'), nullable=True))
    op.add_column('tab_vpn_device', sa.Column('pushed_hash', sa.String(length=64), nullable=False))
    op.add_column('tab_vpn_link', sa.Column('remote_event_at', sa.DateTime().with_variant(mysql.DATETIME(fsp=6), 'mysql'), nullable=True))
    op.add_column('tab_vpn_link', sa.Column('pushed_hash', sa.String(length=64), nullable=False))
    op.add_column('tab_vpn_peer_label', sa.Column('remote_event_at', sa.DateTime().with_variant(mysql.DATETIME(fsp=6), 'mysql'), nullable=True))
    op.add_column('tab_vpn_peer_label', sa.Column('pushed_hash', sa.String(length=64), nullable=False))
    op.add_column('tab_vpn_remote_org', sa.Column('remote_event_at', sa.DateTime().with_variant(mysql.DATETIME(fsp=6), 'mysql'), nullable=True))
    op.add_column('tab_vpn_remote_org', sa.Column('pushed_hash', sa.String(length=64), nullable=False))
    op.add_column('tab_vpn_remote_user', sa.Column('remote_event_at', sa.DateTime().with_variant(mysql.DATETIME(fsp=6), 'mysql'), nullable=True))
    op.add_column('tab_vpn_remote_user', sa.Column('pushed_hash', sa.String(length=64), nullable=False))
    op.add_column('tab_vpn_server', sa.Column('remote_event_at', sa.DateTime().with_variant(mysql.DATETIME(fsp=6), 'mysql'), nullable=True))
    op.add_column('tab_vpn_server', sa.Column('pushed_hash', sa.String(length=64), nullable=False))
    op.add_column('tab_vpn_server_domain', sa.Column('remote_event_at', sa.DateTime().with_variant(mysql.DATETIME(fsp=6), 'mysql'), nullable=True))
    op.add_column('tab_vpn_server_domain', sa.Column('pushed_hash', sa.String(length=64), nullable=False))
    op.add_column('tab_vpn_session', sa.Column('remote_event_at', sa.DateTime().with_variant(mysql.DATETIME(fsp=6), 'mysql'), nullable=True))
    op.add_column('tab_vpn_session', sa.Column('pushed_hash', sa.String(length=64), nullable=False))


def downgrade() -> None:
    op.drop_column('tab_vpn_session', 'pushed_hash')
    op.drop_column('tab_vpn_session', 'remote_event_at')
    op.drop_column('tab_vpn_server_domain', 'pushed_hash')
    op.drop_column('tab_vpn_server_domain', 'remote_event_at')
    op.drop_column('tab_vpn_server', 'pushed_hash')
    op.drop_column('tab_vpn_server', 'remote_event_at')
    op.drop_column('tab_vpn_remote_user', 'pushed_hash')
    op.drop_column('tab_vpn_remote_user', 'remote_event_at')
    op.drop_column('tab_vpn_remote_org', 'pushed_hash')
    op.drop_column('tab_vpn_remote_org', 'remote_event_at')
    op.drop_column('tab_vpn_peer_label', 'pushed_hash')
    op.drop_column('tab_vpn_peer_label', 'remote_event_at')
    op.drop_column('tab_vpn_link', 'pushed_hash')
    op.drop_column('tab_vpn_link', 'remote_event_at')
    op.drop_column('tab_vpn_device', 'pushed_hash')
    op.drop_column('tab_vpn_device', 'remote_event_at')
    op.drop_column('tab_vpn_blocked_ip', 'pushed_hash')
    op.drop_column('tab_vpn_blocked_ip', 'remote_event_at')
    op.drop_column('tab_vpn_app_session', 'pushed_hash')
    op.drop_column('tab_vpn_app_session', 'remote_event_at')
    op.drop_column('tab_vpn_access', 'pushed_hash')
    op.drop_column('tab_vpn_access', 'remote_event_at')
