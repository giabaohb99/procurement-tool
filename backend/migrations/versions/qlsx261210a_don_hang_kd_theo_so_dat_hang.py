"""Đơn hàng KD theo sổ "Cập nhật dữ liệu Drive đặt hàng KD" — một đơn nhiều dòng hàng (10/12/2026).

Một đơn hàng là một sự kiện đặt hàng của khách, gồm nhiều dòng hàng; mỗi dòng là một mã HH mang đủ trường của sổ đặt hàng KD
(trước đây mỗi dòng sổ là một mã đơn riêng). Thêm vào `tab_sales_order_line`: mã yêu cầu của dòng (mã đơn cũ trên sổ, vd
`ATP09042601`), tên pháp lý, dòng công thức (V1 / V2 theo tên pháp lý), màu BTP ruột, NCC thành phẩm đề xuất, chuyên viên sản
xuất phụ trách, lấy mẫu, yêu cầu khác, NVL khách mang qua, VTBB phát sinh thêm ngoài, nội dung sản xuất yêu cầu bổ sung, dự
kiến ngày thu tiền, dự kiến ngày ra hết hàng, SL tồn, ngày ra hết tồn.

Thêm `tab_sales_order_line_batch`: các lần sản xuất xong (sẵn kho NCC) của một dòng và số lượng / ngày báo đã nhận hàng — nhóm
cột *Ngày lần 1-3 / SL lần 1-3* sheet ĐIỀU PHỐI.

Thêm `tab_sales_order.is_urgent` (cờ Đơn gấp, tick tay được, máy tự bật khi lịch gấp), `tab_company.order_letter` (chữ đầu mã
đơn: ABA = A, IDA = I, nội bộ DEGO = N, Dr.Xanh = X, N2SBIO = S) và `tab_supplier.coordinator_employee_id` (chuyên viên sản
xuất phụ trách NCC — dòng hàng chọn NCC nào thì người đó phụ trách).

Revision ID: qlsx261210a
Revises: pdntu261210a
Create Date: 2026-12-10
"""
from alembic import op
import sqlalchemy as sa

revision = "qlsx261210a"
down_revision = "pdntu261210a"
branch_labels = None
depends_on = None

_LINE_STR = (
    ("line_code", 30), ("legal_name", 255), ("formula_line", 255), ("btp_color", 100), ("proposed_supplier_name", 255),
    ("sample_note", 255), ("other_requirements", 1000), ("customer_materials", 500), ("extra_packaging", 500),
    ("production_note", 1000),
)
_LINE_INT = ("proposed_supplier_id", "coordinator_employee_id")
_LINE_DATE = ("expected_collect_date", "sellout_date", "stock_sellout_date")
#  Mã công ty -> chữ đầu mã đơn hàng.
_LETTERS = {"ABA": "A", "NN ABA": "A", "IDA": "I", "DEGO": "N", "DEGO HOLDING": "N", "NPP DR.XANH": "X",
            "HỘ KD DR.XANH": "X", "N2SBIO": "S"}


def upgrade() -> None:
    op.add_column("tab_sales_order", sa.Column("is_urgent", sa.Boolean(), nullable=False, server_default=sa.false()))
    with op.batch_alter_table("tab_sales_order_line") as t:
        for name in _LINE_INT:
            t.add_column(sa.Column(name, sa.BigInteger(), nullable=False, server_default="0"))
        for name, size in _LINE_STR:
            t.add_column(sa.Column(name, sa.String(size), nullable=False, server_default=""))
        for name in _LINE_DATE:
            t.add_column(sa.Column(name, sa.Date(), nullable=True))
        t.add_column(sa.Column("stock_qty", sa.Numeric(18, 3), nullable=False, server_default="0"))
        t.create_index("ix_tab_sales_order_line_line_code", ["line_code"])
    op.create_table(
        "tab_sales_order_line_batch",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("order_id", sa.BigInteger(), nullable=False, index=True),
        sa.Column("line_id", sa.BigInteger(), nullable=False, index=True),
        sa.Column("batch_no", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("ready_date", sa.Date(), nullable=True),
        sa.Column("ready_qty", sa.Numeric(18, 3), nullable=False, server_default="0"),
        sa.Column("received_date", sa.Date(), nullable=True),
        sa.Column("received_qty", sa.Numeric(18, 3), nullable=False, server_default="0"),
        sa.Column("note", sa.String(255), nullable=False, server_default=""),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now()),
        sa.Column("created_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now()),
        sa.Column("updated_by", sa.BigInteger(), nullable=False, server_default="0"),
    )
    op.add_column("tab_supplier", sa.Column("coordinator_employee_id", sa.BigInteger(), nullable=False, server_default="0"))
    op.add_column("tab_company", sa.Column("order_letter", sa.String(5), nullable=False, server_default=""))
    company = sa.table("tab_company", sa.column("code", sa.String), sa.column("order_letter", sa.String))
    for code, letter in _LETTERS.items():
        op.execute(company.update().where(company.c.code == code).values(order_letter=letter))


def downgrade() -> None:
    op.drop_column("tab_company", "order_letter")
    op.drop_column("tab_supplier", "coordinator_employee_id")
    op.drop_table("tab_sales_order_line_batch")
    with op.batch_alter_table("tab_sales_order_line") as t:
        t.drop_index("ix_tab_sales_order_line_line_code")
        t.drop_column("stock_qty")
        for name in _LINE_DATE:
            t.drop_column(name)
        for name, _ in _LINE_STR:
            t.drop_column(name)
        for name in _LINE_INT:
            t.drop_column(name)
    op.drop_column("tab_sales_order", "is_urgent")
