"""bao-CR-810 Kho: thu kho nhan hang theo DMH va dong bo hai chieu so nhan (doc/erp/kho/chuc-nang/03-...md muc 10).

- `tab_warehouse`: `is_defect` (kho loi), `alias` (ma lien ket, tep 04 muc 3).
- `tab_warehouse_keeper`: gan thu kho voi kho, nhieu voi nhieu.
- `tab_po_delivery.created_source`: 1 thu mua lap (moi lan giao cu), 2 kho them.
- `tab_stock_doc.po_sync_mode`: 0 khong theo DMH (moi phieu cu), 1 kho lap, 2 man thu kho lap, 3 tu sinh tu DMH.
- `tab_po_receipt_delta`: phan chenh so nhan cho ghi sang ben kia.

Chi THEM; moi cot moi co `server_default`. Chay lai duoc: kiem ton tai truoc khi tao. Viet tay, khong import `app`.

Revision ID: stock814
Revises: stock813
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "stock814"
down_revision: Union[str, None] = "stock813"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_COLUMNS = (
    ("tab_warehouse", sa.Column("is_defect", sa.Boolean(), nullable=False, server_default="0")),
    ("tab_warehouse", sa.Column("alias", sa.String(255), nullable=False, server_default="")),
    ("tab_po_delivery", sa.Column("created_source", sa.SmallInteger(), nullable=False, server_default="1")),
    ("tab_stock_doc", sa.Column("po_sync_mode", sa.SmallInteger(), nullable=False, server_default="0")),
)


def _insp():
    return sa.inspect(op.get_bind())


def _has_column(table: str, column: str) -> bool:
    return any(c["name"] == column for c in _insp().get_columns(table))


def _audit() -> list:
    return [
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("created_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_by", sa.BigInteger(), nullable=False, server_default="0"),
    ]


def upgrade() -> None:
    for table, column in _COLUMNS:
        if not _has_column(table, column.name):
            op.add_column(table, column.copy())
    if not _insp().has_table("tab_warehouse_keeper"):
        op.create_table(
            "tab_warehouse_keeper",
            *_audit(),
            sa.Column("warehouse_id", sa.BigInteger(), sa.ForeignKey("tab_warehouse.id", ondelete="CASCADE"), nullable=False),
            sa.Column("user_id", sa.BigInteger(), sa.ForeignKey("tab_user.id", ondelete="CASCADE"), nullable=False),
            sa.Column("company_id", sa.BigInteger(), sa.ForeignKey("tab_company.id", ondelete="CASCADE"), nullable=True),
            sa.Column("note", sa.String(255), nullable=False, server_default=""),
            sa.Column("company_key", sa.BigInteger(), sa.Computed("COALESCE(company_id, 0)", persisted=False)),
            sa.UniqueConstraint("warehouse_id", "user_id", "company_key", name="uq_tab_warehouse_keeper_wh_user_company"),
        )
        op.create_index("ix_tab_warehouse_keeper_user", "tab_warehouse_keeper", ["user_id"])
    if not _insp().has_table("tab_po_receipt_delta"):
        op.create_table(
            "tab_po_receipt_delta",
            *_audit(),
            sa.Column("direction", sa.SmallInteger(), nullable=False),
            sa.Column("po_id", sa.BigInteger(), sa.ForeignKey("tab_purchase_order.id", ondelete="CASCADE"), nullable=False),
            sa.Column("po_item_id", sa.BigInteger(), nullable=False, server_default="0"),
            sa.Column("delivery_id", sa.BigInteger(), nullable=False, server_default="0"),
            sa.Column("delivery_no", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("product_code", sa.String(50), nullable=False, server_default=""),
            sa.Column("warehouse_code", sa.String(50), nullable=False, server_default=""),
            sa.Column("receipt_date", sa.Date(), nullable=False),
            sa.Column("qty_delta", sa.Numeric(18, 3), nullable=False, server_default="0"),
            sa.Column("cause", sa.SmallInteger(), nullable=False),
            sa.Column("state", sa.SmallInteger(), nullable=False, server_default="1"),
            sa.Column("stock_doc_id", sa.BigInteger(), sa.ForeignKey("tab_stock_doc.id", ondelete="SET NULL"), nullable=True),
            sa.Column("error", sa.String(500), nullable=False, server_default=""),
            sa.Column("note", sa.String(255), nullable=False, server_default=""),
        )
        op.create_index("ix_tab_po_receipt_delta_po_state", "tab_po_receipt_delta", ["po_id", "state"])
        op.create_index("ix_tab_po_receipt_delta_delivery_state", "tab_po_receipt_delta", ["delivery_id", "state"])


def downgrade() -> None:
    for table in ("tab_po_receipt_delta", "tab_warehouse_keeper"):
        if _insp().has_table(table):
            op.drop_table(table)
    for table, column in reversed(_COLUMNS):
        if _has_column(table, column.name):
            op.drop_column(table, column.name)
