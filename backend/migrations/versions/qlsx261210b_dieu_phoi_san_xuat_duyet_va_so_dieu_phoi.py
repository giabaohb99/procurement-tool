"""Điều phối sản xuất: luồng duyệt Admin SX → QLSX → phân bổ nhân viên điều phối, và sổ điều phối theo dòng (10/12/2026).

`tab_production_order`: `dispatch_status` (Chờ Admin SX duyệt / Chờ QLSX duyệt / Đã phân bổ điều phối / Trả Kinh doanh chỉnh
sửa) + người, ngày, ghi chú của hai bước duyệt, lần *Yêu cầu chỉnh sửa* gần nhất (lý do, người, ngày) và lời Kinh doanh khi
gửi lại. Đơn sản xuất đã có trước luồng này coi như đã phân bổ (đặt `dispatch_status` = 3) để không kẹt đơn đang chạy.

`tab_production_order_line`: các cột của sheet ĐIỀU PHỐI — nhân viên điều phối, NCC sản xuất thực tế, trạng thái đơn, ngày NCC
xác nhận đủ NVL, SL đủ NVL, ngày sẵn kho NCC, diễn giải biến động kế hoạch, trạng thái hóa đơn nhận hàng, SL gửi đơn NCC, kế
hoạch ngày nhận, xe + tài xế, số lô, date, phiếu xuất kho, nguồn BTP, ghi chú điều phối. Các lần sản xuất / đã nhận nằm ở
`tab_sales_order_line_batch` (qlsx261210a).

Revision ID: qlsx261210b
Revises: qlsx261210a
Create Date: 2026-12-10
"""
from alembic import op
import sqlalchemy as sa

revision = "qlsx261210b"
down_revision = "qlsx261210a"
branch_labels = None
depends_on = None

_ORDER_STR = (("admin_note", 500), ("manager_note", 500), ("return_reason", 500), ("resubmit_note", 500))
_ORDER_DT = ("admin_approved_at", "manager_approved_at", "returned_at")
_ORDER_USER = ("admin_approved_by", "manager_approved_by", "returned_by")
_LINE_STR = (("plan_note", 1000), ("receive_vehicle", 255), ("lot_no", 100), ("stock_out_no", 100),
             ("coordinator_note", 1000))
_LINE_DATE = ("materials_ready_date", "supplier_ready_date", "receive_plan_date", "lot_date")
_LINE_QTY = ("qty_materials_ready", "qty_sent_to_supplier")
_LINE_SMALL = ("stage", "invoice_status", "btp_source")


def upgrade() -> None:
    with op.batch_alter_table("tab_production_order") as t:
        t.add_column(sa.Column("dispatch_status", sa.SmallInteger(), nullable=False, server_default="1"))
        for name in _ORDER_USER:
            t.add_column(sa.Column(name, sa.BigInteger(), nullable=False, server_default="0"))
        for name in _ORDER_DT:
            t.add_column(sa.Column(name, sa.DateTime(), nullable=True))
        for name, size in _ORDER_STR:
            t.add_column(sa.Column(name, sa.String(size), nullable=False, server_default=""))
        t.create_index("ix_tab_production_order_dispatch_status", ["dispatch_status"])
    order = sa.table("tab_production_order", sa.column("dispatch_status", sa.SmallInteger))
    op.execute(order.update().values(dispatch_status=3))
    with op.batch_alter_table("tab_production_order_line") as t:
        t.add_column(sa.Column("coordinator_employee_id", sa.BigInteger(), nullable=False, server_default="0"))
        t.add_column(sa.Column("actual_supplier_id", sa.BigInteger(), nullable=False, server_default="0"))
        for name in _LINE_SMALL:
            t.add_column(sa.Column(name, sa.SmallInteger(), nullable=False, server_default="1"))
        for name in _LINE_QTY:
            t.add_column(sa.Column(name, sa.Numeric(18, 3), nullable=False, server_default="0"))
        for name in _LINE_DATE:
            t.add_column(sa.Column(name, sa.Date(), nullable=True))
        for name, size in _LINE_STR:
            t.add_column(sa.Column(name, sa.String(size), nullable=False, server_default=""))
        t.create_index("ix_tab_production_order_line_coordinator_employee_id", ["coordinator_employee_id"])


def downgrade() -> None:
    with op.batch_alter_table("tab_production_order_line") as t:
        t.drop_index("ix_tab_production_order_line_coordinator_employee_id")
        for name, _ in _LINE_STR:
            t.drop_column(name)
        for name in _LINE_DATE + _LINE_QTY + _LINE_SMALL:
            t.drop_column(name)
        t.drop_column("actual_supplier_id")
        t.drop_column("coordinator_employee_id")
    with op.batch_alter_table("tab_production_order") as t:
        t.drop_index("ix_tab_production_order_dispatch_status")
        for name, _ in _ORDER_STR:
            t.drop_column(name)
        for name in _ORDER_DT:
            t.drop_column(name)
        for name in _ORDER_USER:
            t.drop_column(name)
        t.drop_column("dispatch_status")
