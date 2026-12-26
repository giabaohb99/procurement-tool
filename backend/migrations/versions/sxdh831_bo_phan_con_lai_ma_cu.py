"""Yêu cầu sản xuất: cột Bỏ phần còn lại trên dòng; Đơn hàng sản xuất: số đơn cũ trên sheet.

Revision ID: sxdh831
Revises: sxdh830
Create Date: 2026-12-26

Plan mục 15 điều 19 (Bỏ phần còn lại ở thẻ Chờ lên đơn) và ô tìm theo số đơn cũ cho đơn chuyển từ sheet (lát f). Chạy lại được.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "sxdh831"
down_revision: Union[str, None] = "sxdh830"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

LINE = "tab_production_request_line"
ORDER = "tab_production_order"


def _cols(table: str) -> set[str]:
    return {c["name"] for c in sa.inspect(op.get_bind()).get_columns(table)}


def upgrade() -> None:
    have = _cols(LINE)
    if "qty_skipped" not in have:
        op.add_column(LINE, sa.Column("qty_skipped", sa.Numeric(18, 3), nullable=False, server_default="0"))
    if "skip_reason" not in have:
        op.add_column(LINE, sa.Column("skip_reason", sa.String(500), nullable=False, server_default=""))
    if "skipped_by" not in have:
        op.add_column(LINE, sa.Column("skipped_by", sa.BigInteger(), nullable=True))
        op.create_foreign_key("fk_tab_production_request_line_skipped_by", LINE, "tab_employee", ["skipped_by"], ["id"],
                              ondelete="RESTRICT")
    if "skipped_at" not in have:
        op.add_column(LINE, sa.Column("skipped_at", sa.DateTime(), nullable=True))
    if "legacy_code" not in _cols(ORDER):
        op.add_column(ORDER, sa.Column("legacy_code", sa.String(50), nullable=False, server_default=""))
        op.create_index("ix_tab_production_order_legacy_code", ORDER, ["legacy_code"])


def downgrade() -> None:
    if "legacy_code" in _cols(ORDER):
        op.drop_index("ix_tab_production_order_legacy_code", table_name=ORDER)
        op.drop_column(ORDER, "legacy_code")
    have = _cols(LINE)
    if "skipped_by" in have:
        op.drop_constraint("fk_tab_production_request_line_skipped_by", LINE, type_="foreignkey")
    for col in ("skipped_at", "skipped_by", "skip_reason", "qty_skipped"):
        if col in have:
            op.drop_column(LINE, col)
