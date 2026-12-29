"""Mốc nội dung của Yêu cầu và Đơn hàng sản xuất (plan điều 61 L25: hai người cùng sửa một phiếu).

Revision ID: sxdh841
Revises: sxdh840
Create Date: 2026-12-29

Thêm cột `content_version` (số nguyên, mặc định 1) vào `tab_production_request` và `tab_production_order`. Máy chủ tăng số này
mỗi lần nội dung sửa được của phiếu đổi; Lưu và Gửi duyệt nhận số màn đã đọc, lệch thì trả 409 `stale_document`. Phiếu cũ bắt
đầu từ 1. Chạy lại được: cột đã có thì bỏ qua; hạ thì xóa cột nếu có.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "sxdh841"
down_revision: Union[str, None] = "sxdh840"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TABLES = ("tab_production_request", "tab_production_order")
COLUMN = "content_version"


def _has(table: str) -> bool:
    return any(c["name"] == COLUMN for c in sa.inspect(op.get_bind()).get_columns(table))


def upgrade() -> None:
    for table in TABLES:
        if not _has(table):
            op.add_column(table, sa.Column(COLUMN, sa.Integer(), nullable=False, server_default="1"))


def downgrade() -> None:
    for table in TABLES:
        if _has(table):
            op.drop_column(table, COLUMN)
