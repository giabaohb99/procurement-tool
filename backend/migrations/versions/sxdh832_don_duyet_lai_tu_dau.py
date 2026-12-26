"""Đơn hàng sản xuất: cờ duyệt lại từ đầu cho lần gửi duyệt kế tiếp.

Revision ID: sxdh832
Revises: apbranch26
Create Date: 2026-12-26

Plan mục 15 (A1 chốt 11): đổi nơi gia công hoặc công ty của đơn đã từng gửi duyệt thì lần gửi sau bảy bộ phận duyệt lại từ
đầu. Cờ giữ từ lúc sửa tới lúc gửi (`instance_service.start(..., restart_approvals=True)` của gói G1). Chạy lại được.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "sxdh832"
down_revision: Union[str, None] = "apbranch26"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

ORDER = "tab_production_order"


def _cols(table: str) -> set[str]:
    return {c["name"] for c in sa.inspect(op.get_bind()).get_columns(table)}


def upgrade() -> None:
    if "approval_restart" not in _cols(ORDER):
        op.add_column(ORDER, sa.Column("approval_restart", sa.Boolean(), nullable=False, server_default=sa.text("0")))


def downgrade() -> None:
    if "approval_restart" in _cols(ORDER):
        op.drop_column(ORDER, "approval_restart")
