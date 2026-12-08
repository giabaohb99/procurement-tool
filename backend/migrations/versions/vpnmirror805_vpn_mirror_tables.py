"""duoc-CR-805 P2 — 11 bang guong VPN cua webvpn (dego-ketoan) cho phan he Ke toan › Phan quyen ket noi.

Revision ID: vpnmirror805
Revises: stfcancel804
Create Date: 2026-12-07

Vi sao: dong bo HAI CHIEU voi webvpn (ben CHINH, ERP la ben PHU, chot 07/12/2026). Moi bang mang dau vet dong bo
(`remote_id`, `remote_hash`, `remote_updated_at`, `synced_at`, `sync_state`, `local_changed_at`, `last_sync_log_id`) va
xoa mem. Thiet ke: doc/erp/ke-toan/plans/261205-vo-phan-he-ke-toan-duoc-cr-805/phase-02-csdl-vpn.md

upgrade: chi TAO 11 bang `tab_vpn_*` + index, khong dung bang nao khac, khong co du lieu.
downgrade: xoa 11 bang (chua co du lieu that nao phu thuoc).

Sinh bang autogenerate roi GOT chi con phan `tab_vpn_*` (autogenerate quet ra ~1400 dong troi dat cua bang khac, bo het).
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "vpnmirror805"
down_revision: Union[str, None] = "stfcancel804"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('tab_vpn_access',
    sa.Column('remote_id', sa.BigInteger(), nullable=True),
    sa.Column('remote_user_id', sa.BigInteger(), nullable=False),
    sa.Column('server_id', sa.BigInteger(), nullable=False),
    sa.Column('is_allowed', sa.Boolean(), nullable=False),
    sa.Column('granted_by_remote_user_id', sa.BigInteger(), nullable=False),
    sa.Column('granted_at', sa.DateTime(), nullable=True),
    sa.Column('employee_id', sa.BigInteger(), nullable=False),
    sa.Column('company_id', sa.BigInteger(), nullable=False),
    sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('created_by', sa.BigInteger(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_by', sa.BigInteger(), nullable=False),
    sa.Column('is_deleted', sa.Boolean(), server_default=sa.text('0'), nullable=False),
    sa.Column('deleted_at', sa.DateTime(), nullable=True),
    sa.Column('deleted_by', sa.BigInteger(), nullable=False),
    sa.Column('remote_hash', sa.String(length=64), nullable=False),
    sa.Column('remote_updated_at', sa.DateTime(), nullable=True),
    sa.Column('synced_at', sa.DateTime(), nullable=True),
    sa.Column('sync_state', sa.SmallInteger(), nullable=False),
    sa.Column('local_changed_at', sa.DateTime(), nullable=True),
    sa.Column('local_rev', sa.Integer(), nullable=False),
    sa.Column('last_sync_log_id', sa.BigInteger(), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('remote_id', name='uq_vpn_access_remote'),
    sa.UniqueConstraint('remote_user_id', 'server_id', name='uq_vpn_access_user_server')
    )
    op.create_index(op.f('ix_tab_vpn_access_company_id'), 'tab_vpn_access', ['company_id'], unique=False)
    op.create_index(op.f('ix_tab_vpn_access_employee_id'), 'tab_vpn_access', ['employee_id'], unique=False)
    op.create_index(op.f('ix_tab_vpn_access_is_deleted'), 'tab_vpn_access', ['is_deleted'], unique=False)
    op.create_index(op.f('ix_tab_vpn_access_server_id'), 'tab_vpn_access', ['server_id'], unique=False)
    op.create_index(op.f('ix_tab_vpn_access_sync_state'), 'tab_vpn_access', ['sync_state'], unique=False)
    op.create_table('tab_vpn_app_session',
    sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('remote_id', sa.BigInteger(), nullable=True),
    sa.Column('remote_user_id', sa.BigInteger(), nullable=False),
    sa.Column('employee_id', sa.BigInteger(), nullable=False),
    sa.Column('company_id', sa.BigInteger(), nullable=False),
    sa.Column('device_name', sa.String(length=255), nullable=False),
    sa.Column('client_ip', sa.String(length=45), nullable=False),
    sa.Column('status', sa.SmallInteger(), nullable=False),
    sa.Column('logout_reason', sa.SmallInteger(), nullable=True),
    sa.Column('logged_in_at', sa.DateTime(), nullable=True),
    sa.Column('logged_out_at', sa.DateTime(), nullable=True),
    sa.Column('last_heartbeat_at', sa.DateTime(), nullable=True),
    sa.Column('remote_hash', sa.String(length=64), nullable=False),
    sa.Column('remote_updated_at', sa.DateTime(), nullable=True),
    sa.Column('synced_at', sa.DateTime(), nullable=True),
    sa.Column('sync_state', sa.SmallInteger(), nullable=False),
    sa.Column('local_changed_at', sa.DateTime(), nullable=True),
    sa.Column('local_rev', sa.Integer(), nullable=False),
    sa.Column('last_sync_log_id', sa.BigInteger(), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('remote_id', name='uq_vpn_app_session_remote')
    )
    op.create_index(op.f('ix_tab_vpn_app_session_company_id'), 'tab_vpn_app_session', ['company_id'], unique=False)
    op.create_index(op.f('ix_tab_vpn_app_session_sync_state'), 'tab_vpn_app_session', ['sync_state'], unique=False)
    op.create_index('ix_vpn_app_session_employee_status', 'tab_vpn_app_session', ['employee_id', 'status'], unique=False)
    op.create_index('ix_vpn_app_session_remote_user', 'tab_vpn_app_session', ['remote_user_id'], unique=False)
    op.create_index('ix_vpn_app_session_status_login', 'tab_vpn_app_session', ['status', 'logged_in_at'], unique=False)
    op.create_table('tab_vpn_blocked_ip',
    sa.Column('remote_id', sa.BigInteger(), nullable=True),
    sa.Column('ip', sa.String(length=45), nullable=False),
    sa.Column('reason', sa.String(length=255), nullable=False),
    sa.Column('blocked_by_remote_user_id', sa.BigInteger(), nullable=False),
    sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('created_by', sa.BigInteger(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_by', sa.BigInteger(), nullable=False),
    sa.Column('is_deleted', sa.Boolean(), server_default=sa.text('0'), nullable=False),
    sa.Column('deleted_at', sa.DateTime(), nullable=True),
    sa.Column('deleted_by', sa.BigInteger(), nullable=False),
    sa.Column('remote_hash', sa.String(length=64), nullable=False),
    sa.Column('remote_updated_at', sa.DateTime(), nullable=True),
    sa.Column('synced_at', sa.DateTime(), nullable=True),
    sa.Column('sync_state', sa.SmallInteger(), nullable=False),
    sa.Column('local_changed_at', sa.DateTime(), nullable=True),
    sa.Column('local_rev', sa.Integer(), nullable=False),
    sa.Column('last_sync_log_id', sa.BigInteger(), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('remote_id', name='uq_vpn_blocked_ip_remote')
    )
    op.create_index(op.f('ix_tab_vpn_blocked_ip_ip'), 'tab_vpn_blocked_ip', ['ip'], unique=False)
    op.create_index(op.f('ix_tab_vpn_blocked_ip_is_deleted'), 'tab_vpn_blocked_ip', ['is_deleted'], unique=False)
    op.create_index(op.f('ix_tab_vpn_blocked_ip_sync_state'), 'tab_vpn_blocked_ip', ['sync_state'], unique=False)
    op.create_table('tab_vpn_device',
    sa.Column('remote_id', sa.BigInteger(), nullable=True),
    sa.Column('remote_user_id', sa.BigInteger(), nullable=False),
    sa.Column('employee_id', sa.BigInteger(), nullable=False),
    sa.Column('company_id', sa.BigInteger(), nullable=False),
    sa.Column('netbird_peer_id', sa.String(length=255), nullable=False),
    sa.Column('device_name', sa.String(length=255), nullable=False),
    sa.Column('virtual_ip', sa.String(length=45), nullable=False),
    sa.Column('last_seen', sa.DateTime(), nullable=True),
    sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('created_by', sa.BigInteger(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_by', sa.BigInteger(), nullable=False),
    sa.Column('is_deleted', sa.Boolean(), server_default=sa.text('0'), nullable=False),
    sa.Column('deleted_at', sa.DateTime(), nullable=True),
    sa.Column('deleted_by', sa.BigInteger(), nullable=False),
    sa.Column('remote_hash', sa.String(length=64), nullable=False),
    sa.Column('remote_updated_at', sa.DateTime(), nullable=True),
    sa.Column('synced_at', sa.DateTime(), nullable=True),
    sa.Column('sync_state', sa.SmallInteger(), nullable=False),
    sa.Column('local_changed_at', sa.DateTime(), nullable=True),
    sa.Column('local_rev', sa.Integer(), nullable=False),
    sa.Column('last_sync_log_id', sa.BigInteger(), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('remote_id', name='uq_vpn_device_remote')
    )
    op.create_index(op.f('ix_tab_vpn_device_company_id'), 'tab_vpn_device', ['company_id'], unique=False)
    op.create_index(op.f('ix_tab_vpn_device_employee_id'), 'tab_vpn_device', ['employee_id'], unique=False)
    op.create_index(op.f('ix_tab_vpn_device_is_deleted'), 'tab_vpn_device', ['is_deleted'], unique=False)
    op.create_index(op.f('ix_tab_vpn_device_netbird_peer_id'), 'tab_vpn_device', ['netbird_peer_id'], unique=False)
    op.create_index(op.f('ix_tab_vpn_device_remote_user_id'), 'tab_vpn_device', ['remote_user_id'], unique=False)
    op.create_index(op.f('ix_tab_vpn_device_sync_state'), 'tab_vpn_device', ['sync_state'], unique=False)
    op.create_table('tab_vpn_link',
    sa.Column('kind', sa.SmallInteger(), nullable=False),
    sa.Column('left_id', sa.BigInteger(), nullable=False),
    sa.Column('right_id', sa.BigInteger(), nullable=False),
    sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('created_by', sa.BigInteger(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_by', sa.BigInteger(), nullable=False),
    sa.Column('is_deleted', sa.Boolean(), server_default=sa.text('0'), nullable=False),
    sa.Column('deleted_at', sa.DateTime(), nullable=True),
    sa.Column('deleted_by', sa.BigInteger(), nullable=False),
    sa.Column('remote_hash', sa.String(length=64), nullable=False),
    sa.Column('remote_updated_at', sa.DateTime(), nullable=True),
    sa.Column('synced_at', sa.DateTime(), nullable=True),
    sa.Column('sync_state', sa.SmallInteger(), nullable=False),
    sa.Column('local_changed_at', sa.DateTime(), nullable=True),
    sa.Column('local_rev', sa.Integer(), nullable=False),
    sa.Column('last_sync_log_id', sa.BigInteger(), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('kind', 'left_id', 'right_id', name='uq_vpn_link_kind_left_right')
    )
    op.create_index(op.f('ix_tab_vpn_link_is_deleted'), 'tab_vpn_link', ['is_deleted'], unique=False)
    op.create_index(op.f('ix_tab_vpn_link_right_id'), 'tab_vpn_link', ['right_id'], unique=False)
    op.create_index(op.f('ix_tab_vpn_link_sync_state'), 'tab_vpn_link', ['sync_state'], unique=False)
    op.create_table('tab_vpn_peer_label',
    sa.Column('remote_id', sa.BigInteger(), nullable=True),
    sa.Column('netbird_peer_id', sa.String(length=255), nullable=False),
    sa.Column('labeled_by_remote_user_id', sa.BigInteger(), nullable=False),
    sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('created_by', sa.BigInteger(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_by', sa.BigInteger(), nullable=False),
    sa.Column('is_deleted', sa.Boolean(), server_default=sa.text('0'), nullable=False),
    sa.Column('deleted_at', sa.DateTime(), nullable=True),
    sa.Column('deleted_by', sa.BigInteger(), nullable=False),
    sa.Column('remote_hash', sa.String(length=64), nullable=False),
    sa.Column('remote_updated_at', sa.DateTime(), nullable=True),
    sa.Column('synced_at', sa.DateTime(), nullable=True),
    sa.Column('sync_state', sa.SmallInteger(), nullable=False),
    sa.Column('local_changed_at', sa.DateTime(), nullable=True),
    sa.Column('local_rev', sa.Integer(), nullable=False),
    sa.Column('last_sync_log_id', sa.BigInteger(), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('remote_id', name='uq_vpn_peer_label_remote')
    )
    op.create_index(op.f('ix_tab_vpn_peer_label_is_deleted'), 'tab_vpn_peer_label', ['is_deleted'], unique=False)
    op.create_index(op.f('ix_tab_vpn_peer_label_netbird_peer_id'), 'tab_vpn_peer_label', ['netbird_peer_id'], unique=False)
    op.create_index(op.f('ix_tab_vpn_peer_label_sync_state'), 'tab_vpn_peer_label', ['sync_state'], unique=False)
    op.create_table('tab_vpn_remote_org',
    sa.Column('remote_id', sa.BigInteger(), nullable=True),
    sa.Column('kind', sa.SmallInteger(), nullable=False),
    sa.Column('code', sa.String(length=50), nullable=False),
    sa.Column('name', sa.String(length=255), nullable=False),
    sa.Column('tax_code', sa.String(length=20), nullable=False),
    sa.Column('remote_status', sa.SmallInteger(), nullable=False),
    sa.Column('erp_id', sa.BigInteger(), nullable=False),
    sa.Column('match_method', sa.SmallInteger(), nullable=False),
    sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('created_by', sa.BigInteger(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_by', sa.BigInteger(), nullable=False),
    sa.Column('is_deleted', sa.Boolean(), server_default=sa.text('0'), nullable=False),
    sa.Column('deleted_at', sa.DateTime(), nullable=True),
    sa.Column('deleted_by', sa.BigInteger(), nullable=False),
    sa.Column('remote_hash', sa.String(length=64), nullable=False),
    sa.Column('remote_updated_at', sa.DateTime(), nullable=True),
    sa.Column('synced_at', sa.DateTime(), nullable=True),
    sa.Column('sync_state', sa.SmallInteger(), nullable=False),
    sa.Column('local_changed_at', sa.DateTime(), nullable=True),
    sa.Column('local_rev', sa.Integer(), nullable=False),
    sa.Column('last_sync_log_id', sa.BigInteger(), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('kind', 'remote_id', name='uq_vpn_remote_org_kind_remote')
    )
    op.create_index(op.f('ix_tab_vpn_remote_org_code'), 'tab_vpn_remote_org', ['code'], unique=False)
    op.create_index(op.f('ix_tab_vpn_remote_org_erp_id'), 'tab_vpn_remote_org', ['erp_id'], unique=False)
    op.create_index(op.f('ix_tab_vpn_remote_org_is_deleted'), 'tab_vpn_remote_org', ['is_deleted'], unique=False)
    op.create_index(op.f('ix_tab_vpn_remote_org_sync_state'), 'tab_vpn_remote_org', ['sync_state'], unique=False)
    op.create_table('tab_vpn_remote_user',
    sa.Column('remote_id', sa.BigInteger(), nullable=True),
    sa.Column('employee_code', sa.String(length=50), nullable=False),
    sa.Column('full_name', sa.String(length=255), nullable=False),
    sa.Column('email', sa.String(length=255), nullable=False),
    sa.Column('phone', sa.String(length=20), nullable=False),
    sa.Column('title', sa.String(length=100), nullable=False),
    sa.Column('remote_role', sa.SmallInteger(), nullable=False),
    sa.Column('remote_status', sa.SmallInteger(), nullable=False),
    sa.Column('employee_id', sa.BigInteger(), nullable=False),
    sa.Column('company_id', sa.BigInteger(), nullable=False),
    sa.Column('match_method', sa.SmallInteger(), nullable=False),
    sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('created_by', sa.BigInteger(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_by', sa.BigInteger(), nullable=False),
    sa.Column('is_deleted', sa.Boolean(), server_default=sa.text('0'), nullable=False),
    sa.Column('deleted_at', sa.DateTime(), nullable=True),
    sa.Column('deleted_by', sa.BigInteger(), nullable=False),
    sa.Column('remote_hash', sa.String(length=64), nullable=False),
    sa.Column('remote_updated_at', sa.DateTime(), nullable=True),
    sa.Column('synced_at', sa.DateTime(), nullable=True),
    sa.Column('sync_state', sa.SmallInteger(), nullable=False),
    sa.Column('local_changed_at', sa.DateTime(), nullable=True),
    sa.Column('local_rev', sa.Integer(), nullable=False),
    sa.Column('last_sync_log_id', sa.BigInteger(), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('remote_id', name='uq_vpn_remote_user_remote')
    )
    op.create_index(op.f('ix_tab_vpn_remote_user_email'), 'tab_vpn_remote_user', ['email'], unique=False)
    op.create_index(op.f('ix_tab_vpn_remote_user_employee_code'), 'tab_vpn_remote_user', ['employee_code'], unique=False)
    op.create_index(op.f('ix_tab_vpn_remote_user_employee_id'), 'tab_vpn_remote_user', ['employee_id'], unique=False)
    op.create_index(op.f('ix_tab_vpn_remote_user_is_deleted'), 'tab_vpn_remote_user', ['is_deleted'], unique=False)
    op.create_index(op.f('ix_tab_vpn_remote_user_sync_state'), 'tab_vpn_remote_user', ['sync_state'], unique=False)
    op.create_table('tab_vpn_server',
    sa.Column('remote_id', sa.BigInteger(), nullable=True),
    sa.Column('name', sa.String(length=255), nullable=False),
    sa.Column('host', sa.String(length=255), nullable=False),
    sa.Column('port', sa.Integer(), nullable=True),
    sa.Column('status', sa.SmallInteger(), nullable=False),
    sa.Column('description', sa.String(length=255), nullable=False),
    sa.Column('netbird_dst_group_id', sa.String(length=255), nullable=False),
    sa.Column('netbird_src_group_id', sa.String(length=255), nullable=False),
    sa.Column('netbird_policy_id', sa.String(length=255), nullable=False),
    sa.Column('netbird_peer_id', sa.String(length=255), nullable=False),
    sa.Column('dns_label', sa.String(length=255), nullable=False),
    sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('created_by', sa.BigInteger(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_by', sa.BigInteger(), nullable=False),
    sa.Column('is_deleted', sa.Boolean(), server_default=sa.text('0'), nullable=False),
    sa.Column('deleted_at', sa.DateTime(), nullable=True),
    sa.Column('deleted_by', sa.BigInteger(), nullable=False),
    sa.Column('remote_hash', sa.String(length=64), nullable=False),
    sa.Column('remote_updated_at', sa.DateTime(), nullable=True),
    sa.Column('synced_at', sa.DateTime(), nullable=True),
    sa.Column('sync_state', sa.SmallInteger(), nullable=False),
    sa.Column('local_changed_at', sa.DateTime(), nullable=True),
    sa.Column('local_rev', sa.Integer(), nullable=False),
    sa.Column('last_sync_log_id', sa.BigInteger(), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('remote_id', name='uq_vpn_server_remote')
    )
    op.create_index(op.f('ix_tab_vpn_server_is_deleted'), 'tab_vpn_server', ['is_deleted'], unique=False)
    op.create_index(op.f('ix_tab_vpn_server_sync_state'), 'tab_vpn_server', ['sync_state'], unique=False)
    op.create_table('tab_vpn_server_domain',
    sa.Column('remote_id', sa.BigInteger(), nullable=True),
    sa.Column('server_id', sa.BigInteger(), nullable=False),
    sa.Column('name', sa.String(length=255), nullable=False),
    sa.Column('is_primary', sa.Boolean(), nullable=False),
    sa.Column('is_auto', sa.Boolean(), nullable=False),
    sa.Column('netbird_zone_id', sa.String(length=255), nullable=False),
    sa.Column('netbird_record_id', sa.String(length=255), nullable=False),
    sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('created_by', sa.BigInteger(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_by', sa.BigInteger(), nullable=False),
    sa.Column('is_deleted', sa.Boolean(), server_default=sa.text('0'), nullable=False),
    sa.Column('deleted_at', sa.DateTime(), nullable=True),
    sa.Column('deleted_by', sa.BigInteger(), nullable=False),
    sa.Column('remote_hash', sa.String(length=64), nullable=False),
    sa.Column('remote_updated_at', sa.DateTime(), nullable=True),
    sa.Column('synced_at', sa.DateTime(), nullable=True),
    sa.Column('sync_state', sa.SmallInteger(), nullable=False),
    sa.Column('local_changed_at', sa.DateTime(), nullable=True),
    sa.Column('local_rev', sa.Integer(), nullable=False),
    sa.Column('last_sync_log_id', sa.BigInteger(), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('remote_id', name='uq_vpn_server_domain_remote')
    )
    op.create_index(op.f('ix_tab_vpn_server_domain_is_deleted'), 'tab_vpn_server_domain', ['is_deleted'], unique=False)
    op.create_index(op.f('ix_tab_vpn_server_domain_name'), 'tab_vpn_server_domain', ['name'], unique=False)
    op.create_index(op.f('ix_tab_vpn_server_domain_server_id'), 'tab_vpn_server_domain', ['server_id'], unique=False)
    op.create_index(op.f('ix_tab_vpn_server_domain_sync_state'), 'tab_vpn_server_domain', ['sync_state'], unique=False)
    op.create_table('tab_vpn_session',
    sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('remote_id', sa.BigInteger(), nullable=True),
    sa.Column('remote_user_id', sa.BigInteger(), nullable=False),
    sa.Column('employee_id', sa.BigInteger(), nullable=False),
    sa.Column('company_id', sa.BigInteger(), nullable=False),
    sa.Column('server_id', sa.BigInteger(), nullable=False),
    sa.Column('status', sa.SmallInteger(), nullable=False),
    sa.Column('connected_at', sa.DateTime(), nullable=True),
    sa.Column('disconnected_at', sa.DateTime(), nullable=True),
    sa.Column('last_heartbeat_at', sa.DateTime(), nullable=True),
    sa.Column('duration_seconds', sa.Integer(), nullable=True),
    sa.Column('client_ip', sa.String(length=45), nullable=False),
    sa.Column('client_virtual_ip', sa.String(length=45), nullable=False),
    sa.Column('server_virtual_ip', sa.String(length=45), nullable=False),
    sa.Column('netbird_peer_id', sa.String(length=255), nullable=False),
    sa.Column('device_name', sa.String(length=255), nullable=False),
    sa.Column('remote_hash', sa.String(length=64), nullable=False),
    sa.Column('remote_updated_at', sa.DateTime(), nullable=True),
    sa.Column('synced_at', sa.DateTime(), nullable=True),
    sa.Column('sync_state', sa.SmallInteger(), nullable=False),
    sa.Column('local_changed_at', sa.DateTime(), nullable=True),
    sa.Column('local_rev', sa.Integer(), nullable=False),
    sa.Column('last_sync_log_id', sa.BigInteger(), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('remote_id', name='uq_vpn_session_remote')
    )
    op.create_index(op.f('ix_tab_vpn_session_company_id'), 'tab_vpn_session', ['company_id'], unique=False)
    op.create_index(op.f('ix_tab_vpn_session_sync_state'), 'tab_vpn_session', ['sync_state'], unique=False)
    op.create_index('ix_vpn_session_employee_status', 'tab_vpn_session', ['employee_id', 'status'], unique=False)
    op.create_index('ix_vpn_session_remote_user', 'tab_vpn_session', ['remote_user_id'], unique=False)
    op.create_index('ix_vpn_session_server_status', 'tab_vpn_session', ['server_id', 'status'], unique=False)
    op.create_index('ix_vpn_session_status_connected', 'tab_vpn_session', ['status', 'connected_at'], unique=False)


def downgrade() -> None:
    op.drop_index('ix_vpn_session_status_connected', table_name='tab_vpn_session')
    op.drop_index('ix_vpn_session_server_status', table_name='tab_vpn_session')
    op.drop_index('ix_vpn_session_remote_user', table_name='tab_vpn_session')
    op.drop_index('ix_vpn_session_employee_status', table_name='tab_vpn_session')
    op.drop_index(op.f('ix_tab_vpn_session_sync_state'), table_name='tab_vpn_session')
    op.drop_index(op.f('ix_tab_vpn_session_company_id'), table_name='tab_vpn_session')
    op.drop_table('tab_vpn_session')
    op.drop_index(op.f('ix_tab_vpn_server_domain_sync_state'), table_name='tab_vpn_server_domain')
    op.drop_index(op.f('ix_tab_vpn_server_domain_server_id'), table_name='tab_vpn_server_domain')
    op.drop_index(op.f('ix_tab_vpn_server_domain_name'), table_name='tab_vpn_server_domain')
    op.drop_index(op.f('ix_tab_vpn_server_domain_is_deleted'), table_name='tab_vpn_server_domain')
    op.drop_table('tab_vpn_server_domain')
    op.drop_index(op.f('ix_tab_vpn_server_sync_state'), table_name='tab_vpn_server')
    op.drop_index(op.f('ix_tab_vpn_server_is_deleted'), table_name='tab_vpn_server')
    op.drop_table('tab_vpn_server')
    op.drop_index(op.f('ix_tab_vpn_remote_user_sync_state'), table_name='tab_vpn_remote_user')
    op.drop_index(op.f('ix_tab_vpn_remote_user_is_deleted'), table_name='tab_vpn_remote_user')
    op.drop_index(op.f('ix_tab_vpn_remote_user_employee_id'), table_name='tab_vpn_remote_user')
    op.drop_index(op.f('ix_tab_vpn_remote_user_employee_code'), table_name='tab_vpn_remote_user')
    op.drop_index(op.f('ix_tab_vpn_remote_user_email'), table_name='tab_vpn_remote_user')
    op.drop_table('tab_vpn_remote_user')
    op.drop_index(op.f('ix_tab_vpn_remote_org_sync_state'), table_name='tab_vpn_remote_org')
    op.drop_index(op.f('ix_tab_vpn_remote_org_is_deleted'), table_name='tab_vpn_remote_org')
    op.drop_index(op.f('ix_tab_vpn_remote_org_erp_id'), table_name='tab_vpn_remote_org')
    op.drop_index(op.f('ix_tab_vpn_remote_org_code'), table_name='tab_vpn_remote_org')
    op.drop_table('tab_vpn_remote_org')
    op.drop_index(op.f('ix_tab_vpn_peer_label_sync_state'), table_name='tab_vpn_peer_label')
    op.drop_index(op.f('ix_tab_vpn_peer_label_netbird_peer_id'), table_name='tab_vpn_peer_label')
    op.drop_index(op.f('ix_tab_vpn_peer_label_is_deleted'), table_name='tab_vpn_peer_label')
    op.drop_table('tab_vpn_peer_label')
    op.drop_index(op.f('ix_tab_vpn_link_sync_state'), table_name='tab_vpn_link')
    op.drop_index(op.f('ix_tab_vpn_link_right_id'), table_name='tab_vpn_link')
    op.drop_index(op.f('ix_tab_vpn_link_is_deleted'), table_name='tab_vpn_link')
    op.drop_table('tab_vpn_link')
    op.drop_index(op.f('ix_tab_vpn_device_sync_state'), table_name='tab_vpn_device')
    op.drop_index(op.f('ix_tab_vpn_device_remote_user_id'), table_name='tab_vpn_device')
    op.drop_index(op.f('ix_tab_vpn_device_netbird_peer_id'), table_name='tab_vpn_device')
    op.drop_index(op.f('ix_tab_vpn_device_is_deleted'), table_name='tab_vpn_device')
    op.drop_index(op.f('ix_tab_vpn_device_employee_id'), table_name='tab_vpn_device')
    op.drop_index(op.f('ix_tab_vpn_device_company_id'), table_name='tab_vpn_device')
    op.drop_table('tab_vpn_device')
    op.drop_index(op.f('ix_tab_vpn_blocked_ip_sync_state'), table_name='tab_vpn_blocked_ip')
    op.drop_index(op.f('ix_tab_vpn_blocked_ip_is_deleted'), table_name='tab_vpn_blocked_ip')
    op.drop_index(op.f('ix_tab_vpn_blocked_ip_ip'), table_name='tab_vpn_blocked_ip')
    op.drop_table('tab_vpn_blocked_ip')
    op.drop_index('ix_vpn_app_session_status_login', table_name='tab_vpn_app_session')
    op.drop_index('ix_vpn_app_session_remote_user', table_name='tab_vpn_app_session')
    op.drop_index('ix_vpn_app_session_employee_status', table_name='tab_vpn_app_session')
    op.drop_index(op.f('ix_tab_vpn_app_session_sync_state'), table_name='tab_vpn_app_session')
    op.drop_index(op.f('ix_tab_vpn_app_session_company_id'), table_name='tab_vpn_app_session')
    op.drop_table('tab_vpn_app_session')
    op.drop_index(op.f('ix_tab_vpn_access_sync_state'), table_name='tab_vpn_access')
    op.drop_index(op.f('ix_tab_vpn_access_server_id'), table_name='tab_vpn_access')
    op.drop_index(op.f('ix_tab_vpn_access_is_deleted'), table_name='tab_vpn_access')
    op.drop_index(op.f('ix_tab_vpn_access_employee_id'), table_name='tab_vpn_access')
    op.drop_index(op.f('ix_tab_vpn_access_company_id'), table_name='tab_vpn_access')
    op.drop_table('tab_vpn_access')
