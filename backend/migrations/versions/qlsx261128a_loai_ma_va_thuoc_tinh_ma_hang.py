"""QLSX đợt đầu (kế hoạch 261128 P1): loại mã, thuộc tính theo loại, giá trị thuộc tính; tab_product thêm code_type_id.

Chỉ dựng cấu trúc, không nạp dữ liệu: danh sách loại mã và thuộc tính nạp bằng `scripts/nap_loai_ma_san_xuat.py` (quản trị sửa
được trên màn nên không để migration ghi đè).

Revision ID: qlsx261128a
Revises: matprice800
Create Date: 2026-11-28
"""
import sqlalchemy as sa
from alembic import op

revision = "qlsx261128a"
down_revision = "matprice800"
branch_labels = None
depends_on = None


def _audit_cols():
    """Bốn cột của AuditMixin, viết như migration `pkgcost784` (NOT NULL, mặc định ở máy chủ)."""
    return [
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("created_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_by", sa.BigInteger(), nullable=False, server_default="0"),
    ]


def upgrade() -> None:
    op.create_table(
        "tab_item_code_type",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("code", sa.String(20), nullable=False, unique=True),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("item_kind", sa.SmallInteger(), nullable=False, server_default="0"),
        sa.Column("code_rule", sa.SmallInteger(), nullable=False, server_default="1"),
        sa.Column("number_width", sa.SmallInteger(), nullable=False, server_default="4"),
        sa.Column("is_stocked", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("name_pattern", sa.String(255), nullable=False, server_default=""),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("note", sa.Text(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        *_audit_cols(),
    )
    op.create_table(
        "tab_attribute",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("code", sa.String(50), nullable=False, unique=True),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("data_type", sa.SmallInteger(), nullable=False, server_default="1"),
        sa.Column("unit_label", sa.String(20), nullable=False, server_default=""),
        sa.Column("is_filterable", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("note", sa.String(255), nullable=False, server_default=""),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        *_audit_cols(),
    )
    op.create_table(
        "tab_attribute_option",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("attribute_id", sa.BigInteger(), nullable=False, index=True),
        sa.Column("value", sa.String(100), nullable=False),
        sa.Column("short_code", sa.String(10), nullable=False, server_default=""),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        *_audit_cols(),
        sa.UniqueConstraint("attribute_id", "value", name="uq_attribute_option_value"),
    )
    op.create_table(
        "tab_code_type_attribute",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("code_type_id", sa.BigInteger(), nullable=False),
        sa.Column("attribute_id", sa.BigInteger(), nullable=False),
        sa.Column("is_required", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("is_identity", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
        *_audit_cols(),
        sa.UniqueConstraint("code_type_id", "attribute_id", name="uq_code_type_attribute"),
    )
    op.create_index("ix_code_type_attribute_sort", "tab_code_type_attribute", ["code_type_id", "sort_order"])
    op.create_table(
        "tab_product_attribute",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("product_id", sa.BigInteger(), nullable=False),
        sa.Column("attribute_id", sa.BigInteger(), nullable=False, index=True),
        sa.Column("value_text", sa.String(255), nullable=False, server_default=""),
        sa.Column("value_num", sa.Numeric(18, 4), nullable=True),
        sa.Column("value_option_id", sa.BigInteger(), nullable=False, server_default="0"),
        *_audit_cols(),
        sa.UniqueConstraint("product_id", "attribute_id", name="uq_product_attribute"),
    )
    op.add_column("tab_product", sa.Column("code_type_id", sa.BigInteger(), nullable=False, server_default="0"))
    op.create_index("ix_tab_product_code_type_id", "tab_product", ["code_type_id"])


def downgrade() -> None:
    op.drop_index("ix_tab_product_code_type_id", table_name="tab_product")
    op.drop_column("tab_product", "code_type_id")
    op.drop_table("tab_product_attribute")
    op.drop_index("ix_code_type_attribute_sort", table_name="tab_code_type_attribute")
    op.drop_table("tab_code_type_attribute")
    op.drop_table("tab_attribute_option")
    op.drop_table("tab_attribute")
    op.drop_table("tab_item_code_type")
