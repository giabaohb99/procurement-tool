"""bao-CR-810 — phan Kho cho San xuat gia cong, dot 1: bang thuong hieu hang hoa, muoi cot cua danh muc kho, chin bang so kho.

Revision ID: stock810
Revises: vpnreset805
Create Date: 2026-12-11

Chi THEM bang va cot; khong doi, khong xoa du lieu dang co. So kho cu cua Thu mua (`tab_inventory*`, `tab_goods_receipt`) khong dung.
Chay lai duoc: moi buoc kiem ton tai truoc khi tao (DDL cua MySQL khong nam trong giao dich, lo dung giua chung thi chay lai).
`tab_product_brand` la bang dung chung voi phan San pham (duoc-CR-809): ben nao chay truoc thi tao, ben sau thay co roi thi bo qua.
Loai nhap xuat KHONG nap o day: `ensure_stock_reasons` trong hai ban seed chen them moi lan khoi dong.
Viet tay, khong autogenerate.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy import inspect

revision: str = "stock810"
down_revision: Union[str, None] = "vpnreset805"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

QTY = sa.Numeric(18, 3)
UNIT_COST = sa.Numeric(18, 4)
MONEY = sa.Numeric(18, 2)

STOCK_TABLES = ("tab_stock_doc_seq", "tab_stock_level", "tab_stock_period", "tab_stock_balance", "tab_stock_ledger",
                "tab_stock_doc_line", "tab_stock_doc", "tab_stock_lot", "tab_stock_reason")
WAREHOUSE_COLUMNS = ("warehouse_type", "company_id", "supplier_id", "parent_id", "is_group", "uses_stock_ledger", "misa_code",
                     "contact_name", "contact_phone", "note")
WAREHOUSE_FKS = (("fk_tab_warehouse_company", "company_id", "tab_company"),
                 ("fk_tab_warehouse_supplier", "supplier_id", "tab_supplier"),
                 ("fk_tab_warehouse_parent", "parent_id", "tab_warehouse"))


def _insp():
    return inspect(op.get_bind())


def _has_table(name: str) -> bool:
    return _insp().has_table(name)


def _has_column(table: str, column: str) -> bool:
    return any(c["name"] == column for c in _insp().get_columns(table))


def _has_fk(table: str, name: str) -> bool:
    return any(fk.get("name") == name for fk in _insp().get_foreign_keys(table))


def _has_index(table: str, name: str) -> bool:
    return any(ix.get("name") == name for ix in _insp().get_indexes(table))


def _audit() -> list:
    return [
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("created_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_by", sa.BigInteger(), nullable=False, server_default="0"),
    ]


def _ref(name: str, target: str, nullable: bool = False, ondelete: str = "RESTRICT") -> sa.Column:
    return sa.Column(name, sa.BigInteger(), sa.ForeignKey(f"{target}.id", ondelete=ondelete), nullable=nullable)


def _text(name: str, length: int) -> sa.Column:
    return sa.Column(name, sa.String(length), nullable=False, server_default="")


def _flag(name: str, default: bool = False) -> sa.Column:
    return sa.Column(name, sa.Boolean(), nullable=False, server_default="1" if default else "0")


def _upgrade_product_brand() -> None:
    if not _has_table("tab_product_brand"):
        op.create_table(
            "tab_product_brand",
            *_audit(),
            sa.Column("code", sa.String(25), nullable=False),
            sa.Column("name", sa.String(100), nullable=False),
            _text("order_dept_code", 25),
            sa.Column("default_company_id", sa.BigInteger(), nullable=True),
            _flag("is_active", True),
            sa.UniqueConstraint("code", name="uq_tab_product_brand_code"),
            sa.ForeignKeyConstraint(["default_company_id"], ["tab_company.id"], ondelete="RESTRICT",
                                    name="fk_tab_product_brand_default_company"),
        )
        return
    if not _has_column("tab_product_brand", "default_company_id"):
        op.add_column("tab_product_brand", sa.Column("default_company_id", sa.BigInteger(), nullable=True))
    #  Kiểm theo CỘT, không theo tên: bảng tạo bởi bản trước của migration này có khóa ngoài do MySQL tự đặt tên.
    has_company_fk = any(fk.get("constrained_columns") == ["default_company_id"]
                         for fk in _insp().get_foreign_keys("tab_product_brand"))
    if not has_company_fk:
        op.create_foreign_key("fk_tab_product_brand_default_company", "tab_product_brand", "tab_company",
                              ["default_company_id"], ["id"], ondelete="RESTRICT")


def _upgrade_warehouse() -> None:
    new_columns = {
        "warehouse_type": sa.Column("warehouse_type", sa.SmallInteger(), nullable=False, server_default="0"),
        "company_id": sa.Column("company_id", sa.BigInteger(), nullable=True),
        "supplier_id": sa.Column("supplier_id", sa.BigInteger(), nullable=True),
        "parent_id": sa.Column("parent_id", sa.BigInteger(), nullable=True),
        "is_group": _flag("is_group"),
        "uses_stock_ledger": _flag("uses_stock_ledger"),
        "misa_code": _text("misa_code", 50),
        "contact_name": _text("contact_name", 100),
        "contact_phone": _text("contact_phone", 30),
        "note": _text("note", 500),
    }
    for name in WAREHOUSE_COLUMNS:
        if not _has_column("tab_warehouse", name):
            op.add_column("tab_warehouse", new_columns[name])
    #  Chi muc truoc, khoa ngoai sau: MySQL khong tu de them chi muc an cho cot da co chi muc.
    if not _has_index("tab_warehouse", "ix_tab_warehouse_parent_id"):
        op.create_index("ix_tab_warehouse_parent_id", "tab_warehouse", ["parent_id"])
    for fk_name, column, target in WAREHOUSE_FKS:
        if not _has_fk("tab_warehouse", fk_name):
            op.create_foreign_key(fk_name, "tab_warehouse", target, [column], ["id"], ondelete="RESTRICT")


def _create_stock_tables() -> None:
    if not _has_table("tab_stock_reason"):
        op.create_table(
            "tab_stock_reason",
            *_audit(),
            sa.Column("code", sa.String(25), nullable=False),
            sa.Column("name", sa.String(100), nullable=False),
            sa.Column("doc_type", sa.SmallInteger(), nullable=False),
            sa.Column("report_group", sa.SmallInteger(), nullable=False),
            _flag("is_loss"), _flag("is_zero_cost"), _flag("needs_source"), _flag("is_system"),
            _text("account_hint", 50),
            _text("description", 255),
            sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
            _flag("is_active", True),
            sa.UniqueConstraint("code", name="uq_tab_stock_reason_code"),
            sa.UniqueConstraint("name", name="uq_tab_stock_reason_name"),
        )

    if not _has_table("tab_stock_lot"):
        op.create_table(
            "tab_stock_lot",
            *_audit(),
            _ref("product_id", "tab_product"),
            _text("product_code", 50),
            sa.Column("lot_no", sa.String(50), nullable=False),
            _ref("supplier_id", "tab_supplier", nullable=True),
            sa.Column("mfg_date", sa.Date(), nullable=True),
            sa.Column("exp_date", sa.Date(), nullable=True),
            _text("cas_no", 50),
            _text("lab_note", 255),
            _flag("is_usable", True),
            _text("note", 255),
            sa.Column("supplier_key", sa.BigInteger(), sa.Computed("COALESCE(supplier_id, 0)", persisted=False)),
            sa.UniqueConstraint("product_id", "lot_no", "supplier_key", name="uq_tab_stock_lot_product_lot_supplier"),
        )
        op.create_index("ix_tab_stock_lot_exp_date", "tab_stock_lot", ["exp_date"])

    if not _has_table("tab_stock_doc"):
        op.create_table(
            "tab_stock_doc",
            *_audit(),
            sa.Column("code", sa.String(30), nullable=False),
            sa.Column("doc_type", sa.SmallInteger(), nullable=False),
            _ref("reason_id", "tab_stock_reason", nullable=True),
            sa.Column("status", sa.SmallInteger(), nullable=False, server_default="1"),
            sa.Column("doc_date", sa.Date(), nullable=False),
            sa.Column("posted_at", sa.DateTime(), nullable=True),
            sa.Column("posted_by", sa.BigInteger(), nullable=True),
            _ref("company_id", "tab_company", nullable=True),
            _ref("warehouse_id", "tab_warehouse"),
            _ref("to_warehouse_id", "tab_warehouse", nullable=True),
            _ref("partner_id", "tab_supplier", nullable=True),
            sa.Column("source_type", sa.SmallInteger(), nullable=False, server_default="0"),
            sa.Column("source_id", sa.BigInteger(), nullable=False, server_default="0"),
            _text("source_code", 50),
            _ref("reverses_doc_id", "tab_stock_doc", nullable=True),
            _text("invoice_no", 255),
            _text("ext_order_code", 50),
            _text("sales_order_code", 50),
            _text("cost_note", 255),
            sa.Column("extra_cost", MONEY, nullable=False, server_default="0"),
            _flag("extra_cost_in_stock", True),
            _text("extra_cost_note", 255),
            _text("driver_name", 100),
            _text("vehicle_no", 30),
            sa.Column("requested_by", sa.BigInteger(), nullable=True),
            _text("note", 500),
            _text("print_note", 500),
            _flag("is_auto"),
            sa.Column("doc_no", sa.String(30), nullable=True),
            _ref("counter_company_id", "tab_company", nullable=True),
            _ref("dest_warehouse_id", "tab_warehouse", nullable=True),
            _text("receiver_name", 100),
            _text("deliverer_name", 100),
            _text("delivery_address", 255),
            sa.UniqueConstraint("code", name="uq_tab_stock_doc_code"),
            sa.UniqueConstraint("reverses_doc_id", name="uq_tab_stock_doc_reverses_doc_id"),
            sa.UniqueConstraint("company_id", "doc_no", name="uq_tab_stock_doc_company_doc_no"),
        )
        op.create_index("ix_tab_stock_doc_warehouse_date", "tab_stock_doc", ["warehouse_id", "doc_date"])
        op.create_index("ix_tab_stock_doc_status_date", "tab_stock_doc", ["status", "doc_date"])
        op.create_index("ix_tab_stock_doc_source", "tab_stock_doc", ["source_type", "source_id"])
        op.create_index("ix_tab_stock_doc_partner_date", "tab_stock_doc", ["partner_id", "doc_date"])

    if not _has_table("tab_stock_doc_line"):
        op.create_table(
            "tab_stock_doc_line",
            *_audit(),
            _ref("doc_id", "tab_stock_doc", ondelete="CASCADE"),
            sa.Column("line_no", sa.SmallInteger(), nullable=False, server_default="1"),
            _ref("product_id", "tab_product"),
            _text("product_code", 50),
            _ref("brand_id", "tab_product_brand", nullable=True),
            sa.Column("condition", sa.SmallInteger(), nullable=False, server_default="1"),
            _ref("lot_id", "tab_stock_lot", nullable=True),
            sa.Column("owner_type", sa.SmallInteger(), nullable=False, server_default="1"),
            sa.Column("owner_id", sa.BigInteger(), nullable=False, server_default="0"),
            _ref("to_brand_id", "tab_product_brand", nullable=True),
            sa.Column("to_condition", sa.SmallInteger(), nullable=True),
            _ref("to_lot_id", "tab_stock_lot", nullable=True),
            sa.Column("qty", QTY, nullable=False, server_default="0"),
            _ref("unit_id", "tab_unit"),
            sa.Column("pack_qty", QTY, nullable=True),
            sa.Column("pack_size", sa.Integer(), nullable=True),
            sa.Column("unit_cost", UNIT_COST, nullable=True),
            sa.Column("amount", MONEY, nullable=True),
            sa.Column("sale_price", UNIT_COST, nullable=True),
            sa.Column("source_line_id", sa.BigInteger(), nullable=False, server_default="0"),
            sa.Column("qty_requested", QTY, nullable=True),
            _ref("entry_unit_id", "tab_unit", nullable=True),
            sa.Column("entry_qty", QTY, nullable=True),
            sa.Column("entry_factor", sa.Numeric(18, 6), nullable=False, server_default="1"),
            sa.Column("vat_rate", sa.Numeric(5, 2), nullable=True),
            sa.Column("sale_amount", MONEY, nullable=True),
            sa.Column("expense_amount", MONEY, nullable=True),
            _ref("ref_line_id", "tab_stock_doc_line", nullable=True),
            sa.Column("aged_from", sa.Date(), nullable=True),
            sa.Column("reservation_id", sa.BigInteger(), nullable=True),
            _text("note", 255),
        )
        op.create_index("ix_tab_stock_doc_line_doc_line", "tab_stock_doc_line", ["doc_id", "line_no"])
        op.create_index("ix_tab_stock_doc_line_source_line", "tab_stock_doc_line", ["source_line_id"])
        op.create_index("ix_tab_stock_doc_line_reservation", "tab_stock_doc_line", ["reservation_id"])

    if not _has_table("tab_stock_ledger"):
        op.create_table(
            "tab_stock_ledger",
            *_audit(),
            _ref("doc_id", "tab_stock_doc"),
            _ref("doc_line_id", "tab_stock_doc_line"),
            sa.Column("doc_type", sa.SmallInteger(), nullable=False),
            sa.Column("reason_id", sa.BigInteger(), nullable=True),
            sa.Column("doc_date", sa.Date(), nullable=False),
            sa.Column("posted_at", sa.DateTime(), nullable=False),
            _ref("company_id", "tab_company"),
            _ref("warehouse_id", "tab_warehouse"),
            _ref("product_id", "tab_product"),
            _text("product_code", 50),
            _ref("brand_id", "tab_product_brand", nullable=True),
            _ref("lot_id", "tab_stock_lot", nullable=True),
            sa.Column("condition", sa.SmallInteger(), nullable=False, server_default="1"),
            sa.Column("owner_type", sa.SmallInteger(), nullable=False, server_default="1"),
            sa.Column("owner_id", sa.BigInteger(), nullable=False, server_default="0"),
            sa.Column("qty", QTY, nullable=False, server_default="0"),
            sa.Column("unit_cost", UNIT_COST, nullable=False, server_default="0"),
            sa.Column("amount", MONEY, nullable=False, server_default="0"),
            _flag("is_transfer_leg"),
            _flag("is_reversal"),
        )
        op.create_index("ix_tab_stock_ledger_wh_product_date", "tab_stock_ledger",
                        ["warehouse_id", "product_id", "doc_date", "id"])
        op.create_index("ix_tab_stock_ledger_date_wh", "tab_stock_ledger", ["doc_date", "warehouse_id"])
        op.create_index("ix_tab_stock_ledger_product_date", "tab_stock_ledger", ["product_id", "doc_date"])

    if not _has_table("tab_stock_balance"):
        op.create_table(
            "tab_stock_balance",
            *_audit(),
            _ref("company_id", "tab_company"),
            _ref("warehouse_id", "tab_warehouse"),
            _ref("product_id", "tab_product"),
            _text("product_code", 50),
            _ref("brand_id", "tab_product_brand", nullable=True),
            _ref("lot_id", "tab_stock_lot", nullable=True),
            sa.Column("condition", sa.SmallInteger(), nullable=False, server_default="1"),
            sa.Column("owner_type", sa.SmallInteger(), nullable=False, server_default="1"),
            sa.Column("owner_id", sa.BigInteger(), nullable=False, server_default="0"),
            sa.Column("qty", QTY, nullable=False, server_default="0"),
            sa.Column("value", MONEY, nullable=False, server_default="0"),
            sa.Column("avg_cost", UNIT_COST, nullable=False, server_default="0"),
            sa.Column("last_in_date", sa.Date(), nullable=True),
            sa.Column("last_out_date", sa.Date(), nullable=True),
            sa.Column("brand_key", sa.BigInteger(), sa.Computed("COALESCE(brand_id, 0)", persisted=False)),
            sa.Column("lot_key", sa.BigInteger(), sa.Computed("COALESCE(lot_id, 0)", persisted=False)),
            sa.UniqueConstraint("company_id", "warehouse_id", "product_id", "brand_key", "condition", "lot_key",
                                "owner_type", "owner_id", name="uq_tab_stock_balance_key"),
            sa.CheckConstraint("qty >= 0", name="ck_tab_stock_balance_qty_nonneg"),
            sa.CheckConstraint("value >= 0", name="ck_tab_stock_balance_value_nonneg"),
        )
        op.create_index("ix_tab_stock_balance_product", "tab_stock_balance", ["product_id"])
        op.create_index("ix_tab_stock_balance_wh_qty", "tab_stock_balance", ["warehouse_id", "qty"])

    if not _has_table("tab_stock_period"):
        op.create_table(
            "tab_stock_period",
            *_audit(),
            _ref("warehouse_id", "tab_warehouse"),
            sa.Column("period", sa.String(6), nullable=False),
            sa.Column("status", sa.SmallInteger(), nullable=False, server_default="1"),
            sa.Column("closed_at", sa.DateTime(), nullable=True),
            sa.Column("closed_by", sa.BigInteger(), nullable=True),
            sa.Column("reopened_at", sa.DateTime(), nullable=True),
            sa.Column("reopened_by", sa.BigInteger(), nullable=True),
            _text("note", 255),
            sa.UniqueConstraint("warehouse_id", "period", name="uq_tab_stock_period_wh_period"),
        )

    if not _has_table("tab_stock_level"):
        op.create_table(
            "tab_stock_level",
            *_audit(),
            _ref("warehouse_id", "tab_warehouse"),
            _ref("product_id", "tab_product"),
            _text("product_code", 50),
            _ref("brand_id", "tab_product_brand", nullable=True),
            sa.Column("min_qty", QTY, nullable=False, server_default="0"),
            sa.Column("moq", QTY, nullable=False, server_default="0"),
            _ref("supplier_id", "tab_supplier", nullable=True),
            _text("note", 255),
            sa.Column("brand_key", sa.BigInteger(), sa.Computed("COALESCE(brand_id, 0)", persisted=False)),
            sa.UniqueConstraint("warehouse_id", "product_id", "brand_key", name="uq_tab_stock_level_key"),
        )

    if not _has_table("tab_stock_doc_seq"):
        op.create_table(
            "tab_stock_doc_seq",
            *_audit(),
            _ref("company_id", "tab_company"),
            sa.Column("doc_type", sa.SmallInteger(), nullable=False),
            sa.Column("year", sa.SmallInteger(), nullable=False),
            sa.Column("last_no", sa.Integer(), nullable=False, server_default="0"),
            sa.UniqueConstraint("company_id", "doc_type", "year", name="uq_tab_stock_doc_seq_key"),
        )


def upgrade() -> None:
    _upgrade_product_brand()
    _upgrade_warehouse()
    _create_stock_tables()


def downgrade() -> None:
    """Go han phan Kho san xuat: mat toan bo so kho moi. `tab_product_brand` GIU LAI vi phan San pham dung chung."""
    for table in STOCK_TABLES:
        if _has_table(table):
            op.drop_table(table)
    for fk_name, _, _ in WAREHOUSE_FKS:
        if _has_fk("tab_warehouse", fk_name):
            op.drop_constraint(fk_name, "tab_warehouse", type_="foreignkey")
    if _has_index("tab_warehouse", "ix_tab_warehouse_parent_id"):
        op.drop_index("ix_tab_warehouse_parent_id", table_name="tab_warehouse")
    for name in WAREHOUSE_COLUMNS:
        if _has_column("tab_warehouse", name):
            op.drop_column("tab_warehouse", name)
