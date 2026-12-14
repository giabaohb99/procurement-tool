"""Tồn kho thành phẩm theo lô và phương án dùng tồn kho cho đơn hàng (14/12/2026).

- `tab_finished_lot`, `tab_stock_plan`, `tab_stock_plan_line` mới.
- `tab_inventory_move.lot_id`: dòng sổ thuộc lô nào (0 = không theo lô). Tồn của lô tính từ cột này, không lưu riêng.
- `tab_sales_order_line.stock_choice`, `stock_use_qty`: kinh doanh chọn dùng tồn kho hay sản xuất toàn bộ.
- Bù dữ liệu: mỗi lần NCC báo có hàng ĐÃ nhập kho và có dòng sổ thì sinh một lô, gắn dòng sổ vào lô đó.

Revision ID: qlsx261214a
Revises: qlsx261211b
Create Date: 2026-12-14
"""
from alembic import op
import sqlalchemy as sa

revision = "qlsx261214a"
down_revision = "qlsx261211b"
branch_labels = None
depends_on = None


def _audit():
    return [
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("created_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_by", sa.BigInteger(), nullable=False, server_default="0"),
    ]


def _str(name: str, size: int):
    return sa.Column(name, sa.String(size), nullable=False, server_default="")


def _int(name: str):
    return sa.Column(name, sa.BigInteger(), nullable=False, server_default="0")


def _qty(name: str):
    return sa.Column(name, sa.Numeric(18, 3), nullable=False, server_default="0")


def _match_stock_ledger_collation() -> None:
    """Ba bảng mới nối với `tab_inventory_move` theo mã kho. DB cũ mang hai collation lẫn lộn, bảng mới lấy mặc định của DB nên phép
    nối báo lỗi 1267 — đưa bảng mới về đúng collation của sổ kho."""
    bind = op.get_bind()
    if bind.dialect.name != "mysql":
        return
    collation = bind.execute(sa.text(
        "SELECT collation_name FROM information_schema.columns WHERE table_schema = DATABASE() "
        "AND table_name = 'tab_inventory_move' AND column_name = 'warehouse_code'")).scalar()
    for table in ("tab_finished_lot", "tab_stock_plan", "tab_stock_plan_line"):
        op.execute(f"ALTER TABLE {table} CONVERT TO CHARACTER SET utf8mb4 COLLATE {collation}")


def upgrade() -> None:
    op.create_table(
        "tab_finished_lot",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        _int("company_id"), _str("product_code", 50), _str("product_name", 255), _str("unit", 25), _str("lot_no", 50),
        sa.Column("mfg_date", sa.Date(), nullable=True), sa.Column("expiry_date", sa.Date(), nullable=True),
        _int("producer_supplier_id"), _str("producer_name", 255),
        sa.Column("source", sa.SmallInteger(), nullable=False, server_default="1"),
        _int("outsource_order_id"), _str("outsource_order_code", 30), _str("production_order_code", 30),
        _int("receipt_id"), _str("receipt_code", 30), _qty("qty_in"),
        sa.Column("stocked_at", sa.DateTime(), nullable=True), _str("note", 500), *_audit(),
    )
    op.create_index("ix_tab_finished_lot_company_product", "tab_finished_lot", ["company_id", "product_code"])
    for col in ("product_code", "lot_no", "expiry_date", "receipt_id"):
        op.create_index(f"ix_tab_finished_lot_{col}", "tab_finished_lot", [col])

    op.create_table(
        "tab_stock_plan",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("code", sa.String(30), nullable=False), _int("sales_order_id"), _str("sales_order_code", 30),
        _str("customer_name", 255), _int("company_id"),
        sa.Column("status", sa.SmallInteger(), nullable=False, server_default="1"),
        _int("requested_by"), sa.Column("requested_at", sa.DateTime(), nullable=True), _str("request_note", 500),
        _int("decided_by"), sa.Column("decided_at", sa.DateTime(), nullable=True), _str("decision_note", 500),
        _str("return_reason", 500), _int("issued_by"), sa.Column("issued_at", sa.DateTime(), nullable=True), *_audit(),
        sa.UniqueConstraint("code", name="uq_tab_stock_plan_code"),
    )
    for col in ("sales_order_id", "company_id", "status"):
        op.create_index(f"ix_tab_stock_plan_{col}", "tab_stock_plan", [col])

    op.create_table(
        "tab_stock_plan_line",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        _int("plan_id"), _int("sales_order_line_id"), _str("product_code", 50), _str("product_name", 255),
        _str("unit", 25), _int("lot_id"), _str("warehouse_code", 50), _str("to_warehouse_code", 50),
        _str("from_warehouse_code", 50), _qty("qty"), sa.Column("moved_at", sa.DateTime(), nullable=True),
        sa.Column("issued_at", sa.DateTime(), nullable=True), *_audit(),
    )
    for col in ("plan_id", "sales_order_line_id", "product_code", "lot_id"):
        op.create_index(f"ix_tab_stock_plan_line_{col}", "tab_stock_plan_line", [col])

    _match_stock_ledger_collation()
    op.add_column("tab_inventory_move", _int("lot_id"))
    op.create_index("ix_tab_inventory_move_lot_id", "tab_inventory_move", ["lot_id"])
    op.add_column("tab_sales_order_line", sa.Column("stock_choice", sa.SmallInteger(), nullable=False, server_default="0"))
    op.add_column("tab_sales_order_line", _qty("stock_use_qty"))

    #  Bảng cũ mang hai collation khác nhau (utf8mb4_unicode_ci và utf8mb4_0900_ai_ci) nên so mã hàng phải ép về một.
    op.execute("""
        INSERT INTO tab_finished_lot (company_id, product_code, product_name, unit, lot_no, mfg_date, expiry_date,
            producer_supplier_id, producer_name, source, outsource_order_id, outsource_order_code, production_order_code,
            receipt_id, receipt_code, qty_in, stocked_at, created_by, updated_by)
        SELECT o.company_id, o.product_code, o.product_name, o.unit, r.lot_no, r.mfg_date, r.expiry_date, o.supplier_id,
            COALESCE(NULLIF(s.name, ''), s.code, ''), 1, o.id, o.code, o.production_order_code, r.id, r.code,
            r.qty_stocked, r.stocked_at, r.updated_by, r.updated_by
        FROM tab_outsource_receipt r
        JOIN tab_outsource_order o ON o.id = r.order_id
        LEFT JOIN tab_supplier s ON s.id = o.supplier_id
        WHERE r.stocked_at IS NOT NULL AND EXISTS (
            SELECT 1 FROM tab_inventory_move m WHERE m.ref_type = 'outsource_receipt' AND m.ref_id = r.id
              AND m.product_code COLLATE utf8mb4_unicode_ci = o.product_code COLLATE utf8mb4_unicode_ci)
    """)
    op.execute("""
        UPDATE tab_inventory_move SET lot_id = COALESCE((
            SELECT l.id FROM tab_finished_lot l
            WHERE l.receipt_id = tab_inventory_move.ref_id 
              AND l.product_code COLLATE utf8mb4_unicode_ci = tab_inventory_move.product_code COLLATE utf8mb4_unicode_ci), 0)
        WHERE ref_type = 'outsource_receipt'
    """)


def downgrade() -> None:
    op.drop_column("tab_sales_order_line", "stock_use_qty")
    op.drop_column("tab_sales_order_line", "stock_choice")
    op.drop_index("ix_tab_inventory_move_lot_id", "tab_inventory_move")
    op.drop_column("tab_inventory_move", "lot_id")
    op.drop_table("tab_stock_plan_line")
    op.drop_table("tab_stock_plan")
    op.drop_table("tab_finished_lot")
