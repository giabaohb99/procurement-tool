"""Đơn hàng sản xuất: hai chỉ mục cho màn Tiến độ và lần nhập (đo của Agent 3 trên bộ 1.028.080 lần nhập, MySQL 8.4).

Revision ID: sxdh834
Revises: sxdh833
Create Date: 2026-12-26

H16 từ khoảng 480 ms xuống 214 ms khi có hai chỉ mục: đơn theo (nơi gia công, công ty, đã xóa) và lần nhập theo (dòng đơn, đã
bỏ, ngày). Chạy lại được.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "sxdh834"
down_revision: Union[str, None] = "sxdh833"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

INDEXES = (
    ("ix_tab_production_order_processor_company", "tab_production_order", ["processor_id", "company_id", "is_deleted"]),
    ("ix_tab_production_receipt_line_cancel_date", "tab_production_receipt", ["order_line_id", "is_cancelled", "doc_date"]),
)


def _names(table: str) -> set[str]:
    return {i["name"] for i in sa.inspect(op.get_bind()).get_indexes(table)}


def upgrade() -> None:
    for name, table, cols in INDEXES:
        if name not in _names(table):
            op.create_index(name, table, cols)


def downgrade() -> None:
    for name, table, _ in INDEXES:
        if name in _names(table):
            op.drop_index(name, table_name=table)
