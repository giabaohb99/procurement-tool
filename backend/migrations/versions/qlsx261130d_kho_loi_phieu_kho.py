"""QLSX đợt đầu (kế hoạch 261128 P3): loại giao dịch kho, phiếu kho + dòng; ba nhóm tồn và nguồn phiếu trên sổ tồn.

Dòng sổ cũ (nhận hàng từ ĐMH, điều chỉnh tay) nhận `bucket` = 1 (thực tế), `txn_type_id` = 0 qua giá trị mặc định — tồn và giá
trị tồn không đổi. Viết tay, không autogenerate.

Revision ID: qlsx261130d
Revises: qlsx261130c
Create Date: 2026-11-30
"""
import sqlalchemy as sa
from alembic import op

revision = "qlsx261130d"
down_revision = "qlsx261130c"
branch_labels = None
depends_on = None


def _audit_cols():
    return [sa.Column("created_at", sa.DateTime(), server_default=sa.func.now()),
            sa.Column("created_by", sa.BigInteger(), nullable=False, server_default="0"),
            sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now()),
            sa.Column("updated_by", sa.BigInteger(), nullable=False, server_default="0")]


def upgrade() -> None:
    op.create_table(
        "tab_stock_txn_type",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("code", sa.String(30), nullable=False),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("direction", sa.SmallInteger(), nullable=False, server_default="1"),
        sa.Column("bucket", sa.SmallInteger(), nullable=False, server_default="1"),
        sa.Column("txn_group", sa.SmallInteger(), nullable=False, server_default="1"),
        sa.Column("is_transfer", sa.Boolean(), nullable=False, server_default=sa.text("0")),
        sa.Column("is_opening", sa.Boolean(), nullable=False, server_default=sa.text("0")),
        sa.Column("is_loss", sa.Boolean(), nullable=False, server_default=sa.text("0")),
        sa.Column("item_scope", sa.String(50), nullable=False, server_default=""),
        sa.Column("description", sa.String(255), nullable=False, server_default=""),
        sa.Column("source", sa.String(100), nullable=False, server_default=""),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("1")),
        *_audit_cols(),
    )
    op.create_index("ix_tab_stock_txn_type_code", "tab_stock_txn_type", ["code"], unique=True)

    op.create_table(
        "tab_stock_doc",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("code", sa.String(30), nullable=False),
        sa.Column("doc_date", sa.Date(), nullable=False),
        sa.Column("txn_type_id", sa.BigInteger(), nullable=False),
        sa.Column("company_id", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("department_id", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("from_warehouse_code", sa.String(50), nullable=False, server_default=""),
        sa.Column("to_warehouse_code", sa.String(50), nullable=False, server_default=""),
        sa.Column("brand_code", sa.String(50), nullable=False, server_default=""),
        sa.Column("status", sa.SmallInteger(), nullable=False, server_default="1"),
        sa.Column("reason", sa.String(500), nullable=False, server_default=""),
        sa.Column("receiver", sa.String(255), nullable=False, server_default=""),
        sa.Column("posted_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("posted_at", sa.DateTime(), nullable=True),
        *_audit_cols(),
        sa.Column("is_deleted", sa.Boolean(), nullable=False, server_default=sa.text("0")),
        sa.Column("deleted_at", sa.DateTime(), nullable=True),
        sa.Column("deleted_by", sa.BigInteger(), nullable=False, server_default="0"),
    )
    op.create_index("ix_tab_stock_doc_code", "tab_stock_doc", ["code"], unique=True)
    for col in ("txn_type_id", "company_id", "department_id", "status", "is_deleted"):
        op.create_index(f"ix_tab_stock_doc_{col}", "tab_stock_doc", [col])

    op.create_table(
        "tab_stock_doc_line",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("doc_id", sa.BigInteger(), nullable=False),
        sa.Column("line_no", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("product_code", sa.String(50), nullable=False),
        sa.Column("product_name", sa.String(255), nullable=False, server_default=""),
        sa.Column("unit", sa.String(25), nullable=False, server_default=""),
        sa.Column("qty", sa.Numeric(18, 3), nullable=False, server_default="0"),
        sa.Column("unit_price", sa.Numeric(18, 4), nullable=False, server_default="0"),
        sa.Column("note", sa.String(255), nullable=False, server_default=""),
        *_audit_cols(),
    )
    op.create_index("ix_tab_stock_doc_line_doc_id", "tab_stock_doc_line", ["doc_id"])

    op.add_column("tab_inventory", sa.Column("qty_temp", sa.Numeric(18, 3), nullable=False, server_default="0"))
    op.add_column("tab_inventory", sa.Column("qty_defect", sa.Numeric(18, 3), nullable=False, server_default="0"))
    op.add_column("tab_inventory_move", sa.Column("txn_type_id", sa.BigInteger(), nullable=False, server_default="0"))
    op.add_column("tab_inventory_move", sa.Column("bucket", sa.SmallInteger(), nullable=False, server_default="1"))
    op.add_column("tab_inventory_move", sa.Column("doc_id", sa.BigInteger(), nullable=False, server_default="0"))
    op.add_column("tab_inventory_move", sa.Column("doc_line_id", sa.BigInteger(), nullable=False, server_default="0"))
    op.add_column("tab_inventory_move", sa.Column("brand_code", sa.String(50), nullable=False, server_default=""))
    op.create_index("ix_tab_inventory_move_doc_id", "tab_inventory_move", ["doc_id"])


def downgrade() -> None:
    op.drop_index("ix_tab_inventory_move_doc_id", table_name="tab_inventory_move")
    for col in ("brand_code", "doc_line_id", "doc_id", "bucket", "txn_type_id"):
        op.drop_column("tab_inventory_move", col)
    op.drop_column("tab_inventory", "qty_defect")
    op.drop_column("tab_inventory", "qty_temp")
    op.drop_table("tab_stock_doc_line")
    op.drop_table("tab_stock_doc")
    op.drop_table("tab_stock_txn_type")
