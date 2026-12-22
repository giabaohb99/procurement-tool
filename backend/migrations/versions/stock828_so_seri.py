"""bao-CR-810 Kho: sổ seri — hai bảng `tab_stock_serial` (một dòng cho mỗi số seri) và `tab_stock_serial_line` (nối seri với
dòng phiếu).

Thiết kế `doc/erp/kho/tai-lieu-ky-thuat/08-lo-han-dung-so-seri.md` mục 6.1; hợp đồng API
`doc/erp/kho/plans/261221-lo-han-dung-so-seri/hop-dong-api-seri.md`. Trạng thái seri là `StockSerialStatus` (1 Trong kho,
2 Đã ra khỏi kho, 3 Chưa nhập). Viết tay, chạy lại được: bảng đã có thì bỏ qua.

Revision ID: stock828
Revises: stock827
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "stock828"
down_revision: Union[str, None] = "stock827"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _tables() -> set[str]:
    return set(sa.inspect(op.get_bind()).get_table_names())


def _audit() -> list[sa.Column]:
    return [
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("created_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_by", sa.BigInteger(), nullable=False, server_default="0"),
    ]


def upgrade() -> None:
    tables = _tables()
    if "tab_stock_serial" not in tables:
        op.create_table(
            "tab_stock_serial",
            sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
            sa.Column("product_id", sa.BigInteger(), sa.ForeignKey("tab_product.id", ondelete="RESTRICT"), nullable=False),
            sa.Column("product_code", sa.String(50), nullable=False, server_default=""),
            sa.Column("serial_no", sa.String(80), nullable=False),
            sa.Column("lot_id", sa.BigInteger(), sa.ForeignKey("tab_stock_lot.id", ondelete="RESTRICT"), nullable=True),
            sa.Column("status", sa.SmallInteger(), nullable=False, server_default="1"),
            sa.Column("company_id", sa.BigInteger(), sa.ForeignKey("tab_company.id", ondelete="RESTRICT"), nullable=True),
            sa.Column("warehouse_id", sa.BigInteger(), sa.ForeignKey("tab_warehouse.id", ondelete="RESTRICT"), nullable=True),
            sa.Column("brand_id", sa.BigInteger(), sa.ForeignKey("tab_product_brand.id", ondelete="RESTRICT"), nullable=True),
            sa.Column("condition", sa.SmallInteger(), nullable=True),
            sa.Column("owner_type", sa.SmallInteger(), nullable=True),
            sa.Column("owner_id", sa.BigInteger(), nullable=True),
            sa.Column("last_doc_id", sa.BigInteger(), sa.ForeignKey("tab_stock_doc.id", ondelete="RESTRICT"), nullable=True),
            sa.Column("last_doc_line_id", sa.BigInteger(), sa.ForeignKey("tab_stock_doc_line.id", ondelete="RESTRICT"),
                      nullable=True),
            sa.Column("last_partner_id", sa.BigInteger(), sa.ForeignKey("tab_supplier.id", ondelete="RESTRICT"), nullable=True),
            *_audit(),
            sa.UniqueConstraint("product_id", "serial_no", name="uq_tab_stock_serial_product_serial"),
        )
        op.create_index("ix_tab_stock_serial_pick", "tab_stock_serial", ["warehouse_id", "product_id", "status"])
        op.create_index("ix_tab_stock_serial_serial_no", "tab_stock_serial", ["serial_no"])
    if "tab_stock_serial_line" not in tables:
        op.create_table(
            "tab_stock_serial_line",
            sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
            sa.Column("doc_line_id", sa.BigInteger(), sa.ForeignKey("tab_stock_doc_line.id", ondelete="CASCADE"),
                      nullable=False),
            sa.Column("serial_no", sa.String(80), nullable=False),
            sa.Column("serial_id", sa.BigInteger(), sa.ForeignKey("tab_stock_serial.id", ondelete="RESTRICT"), nullable=True),
            sa.Column("prev_snapshot", sa.JSON(), nullable=True),
            *_audit(),
            sa.UniqueConstraint("doc_line_id", "serial_no", name="uq_tab_stock_serial_line_line_serial"),
        )
        op.create_index("ix_tab_stock_serial_line_serial", "tab_stock_serial_line", ["serial_id"])


def downgrade() -> None:
    tables = _tables()
    if "tab_stock_serial_line" in tables:
        op.drop_table("tab_stock_serial_line")
    if "tab_stock_serial" in tables:
        op.drop_table("tab_stock_serial")
