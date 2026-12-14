"""Định mức thành phẩm (BĐM) và công tắc trừ vật tư theo thùng chẵn của NCC gia công.

Kế hoạch 261207, đợt 08/12/2026 (người chủ chọn làm cả hai): định mức bao bì chỉ có 5 ô cố định (chai, nắp, nhãn, nhãn thùng,
thùng) nên thùng con / hộp và BTP không vào được kế hoạch NVL. Bảng `tab_finished_bom` + `tab_finished_bom_line` giữ đủ BTP và
vật tư, có số dùng cho 1 thành phẩm, bên cấp và trạng thái duyệt. Cột `consume_whole_packs` cho NCC trừ nhãn thùng / thùng / thùng
con theo số thùng chẵn thay vì tỷ lệ lẻ.

Revision ID: qlsx261208b
Revises: qlsx261208a
Create Date: 2026-12-08
"""
from alembic import op
import sqlalchemy as sa

revision = "qlsx261208b"
down_revision = "qlsx261208a"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "tab_finished_bom",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("fg_code", sa.String(50), nullable=False),
        sa.Column("status", sa.SmallInteger(), nullable=False, server_default="1"),
        sa.Column("note", sa.String(500), nullable=False, server_default=""),
        sa.Column("approved_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("approved_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now()),
        sa.Column("created_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now()),
        sa.Column("updated_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.UniqueConstraint("fg_code", name="uq_finished_bom_fg_code"),
    )
    op.create_table(
        "tab_finished_bom_line",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("bom_id", sa.BigInteger(), sa.ForeignKey("tab_finished_bom.id", ondelete="CASCADE"), nullable=False),
        sa.Column("line_no", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("material_code", sa.String(50), nullable=False),
        sa.Column("role", sa.SmallInteger(), nullable=False, server_default="8"),
        sa.Column("qty_per_unit", sa.Numeric(18, 6), nullable=False, server_default="0"),
        sa.Column("unit", sa.String(25), nullable=False, server_default=""),
        sa.Column("supply_source", sa.SmallInteger(), nullable=False, server_default="1"),
        sa.Column("note", sa.String(255), nullable=False, server_default=""),
    )
    op.create_index("ix_tab_finished_bom_line_bom_id", "tab_finished_bom_line", ["bom_id"])
    with op.batch_alter_table("tab_supplier_production_profile") as t:
        t.add_column(sa.Column("consume_whole_packs", sa.Boolean(), nullable=False, server_default=sa.false()))


def downgrade() -> None:
    with op.batch_alter_table("tab_supplier_production_profile") as t:
        t.drop_column("consume_whole_packs")
    op.drop_index("ix_tab_finished_bom_line_bom_id", table_name="tab_finished_bom_line")
    op.drop_table("tab_finished_bom_line")
    op.drop_table("tab_finished_bom")
