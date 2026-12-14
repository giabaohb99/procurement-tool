"""Các lần sản xuất / nhận hàng của dòng đơn hàng: thêm vận chuyển, chi phí, hóa đơn, mốc giao (11/12/2026).

Khuôn bảng *Giao hàng (nhiều lần)* của Đơn mua hàng cho `tab_sales_order_line_batch`: kho nhận, đơn vị vận chuyển (mã + tên,
"NCC tự vận chuyển" thì để trống mã), SL gửi + ĐVT vận chuyển, đơn giá + thành tiền vận chuyển, chi phí khác, số + ngày hóa
đơn, ngày cam kết giao, số ngày quy định. Người / lúc ghi nhận dùng sẵn `updated_by` / `updated_at`.

Revision ID: qlsx261211a
Revises: qlsx261210b
Create Date: 2026-12-11
"""
from alembic import op
import sqlalchemy as sa

revision = "qlsx261211a"
down_revision = "qlsx261210b"
branch_labels = None
depends_on = None

_STR = (("warehouse_code", 50), ("carrier_code", 50), ("carrier_name", 255), ("ship_unit", 25), ("invoice_no", 50))
_NUM = (("ship_qty", 18, 3), ("shipping_unit_price", 18, 4), ("shipping_amount", 18, 2), ("other_cost", 18, 2))
_DATE = ("invoice_date", "committed_date")


def upgrade() -> None:
    with op.batch_alter_table("tab_sales_order_line_batch") as t:
        for name, size in _STR:
            t.add_column(sa.Column(name, sa.String(size), nullable=False, server_default=""))
        for name, p, s in _NUM:
            t.add_column(sa.Column(name, sa.Numeric(p, s), nullable=False, server_default="0"))
        for name in _DATE:
            t.add_column(sa.Column(name, sa.Date(), nullable=True))
        t.add_column(sa.Column("std_days", sa.Integer(), nullable=False, server_default="0"))


def downgrade() -> None:
    with op.batch_alter_table("tab_sales_order_line_batch") as t:
        t.drop_column("std_days")
        for name in _DATE:
            t.drop_column(name)
        for name, _p, _s in _NUM:
            t.drop_column(name)
        for name, _ in _STR:
            t.drop_column(name)
