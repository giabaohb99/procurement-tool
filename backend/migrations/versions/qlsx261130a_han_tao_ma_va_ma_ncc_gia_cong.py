"""QLSX đợt đầu (kế hoạch 261128 P1): hạn tạo mã mới của loại mã (câu 12) + bảng mã DEGO ↔ mã NCC gia công (câu 11).

Chỉ dựng cấu trúc. Hạn tạo mã của BTPM (31/12/2026) và dữ liệu mã NCC nạp bằng script (`scripts/nap_loai_ma_san_xuat.py`,
`scripts/nap_ma_ncc_gia_cong.py`) — quản trị sửa được trên màn nên migration không ghi đè. Viết tay, không autogenerate (DB
local lệch sẵn nhiều chỗ không liên quan).

Revision ID: qlsx261130a
Revises: qlsx261128a
Create Date: 2026-11-30
"""
import sqlalchemy as sa
from alembic import op

revision = "qlsx261130a"
down_revision = "qlsx261128a"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("tab_item_code_type", sa.Column("create_until", sa.Date(), nullable=True))
    op.create_table(
        "tab_supplier_item_map",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("supplier_code", sa.String(50), nullable=False),
        sa.Column("supplier_item_code", sa.String(50), nullable=False),
        sa.Column("supplier_item_name", sa.String(255), nullable=False, server_default=""),
        sa.Column("product_code", sa.String(50), nullable=False),
        sa.Column("qty_per_unit", sa.Numeric(18, 3), nullable=False, server_default="1"),
        sa.Column("item_kind", sa.SmallInteger(), nullable=False, server_default="0"),
        sa.Column("status", sa.SmallInteger(), nullable=False, server_default="1"),
        sa.Column("confirmed_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("confirmed_at", sa.DateTime(), nullable=True),
        sa.Column("note", sa.String(500), nullable=False, server_default=""),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("created_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_by", sa.BigInteger(), nullable=False, server_default="0"),
        #  Một mã NCC có thể là một BỘ nhiều mã DEGO (chai + nắp của Hà Long) → duy nhất theo cả ba cột.
        sa.UniqueConstraint("supplier_code", "supplier_item_code", "product_code", name="uq_supplier_item_map"),
    )
    op.create_index("ix_tab_supplier_item_map_supplier_code", "tab_supplier_item_map", ["supplier_code"])
    op.create_index("ix_tab_supplier_item_map_product_code", "tab_supplier_item_map", ["product_code"])


def downgrade() -> None:
    op.drop_index("ix_tab_supplier_item_map_product_code", table_name="tab_supplier_item_map")
    op.drop_index("ix_tab_supplier_item_map_supplier_code", table_name="tab_supplier_item_map")
    op.drop_table("tab_supplier_item_map")
    op.drop_column("tab_item_code_type", "create_until")
