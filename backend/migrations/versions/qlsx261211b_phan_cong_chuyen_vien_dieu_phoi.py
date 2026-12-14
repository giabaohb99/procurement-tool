"""Điều phối sản xuất một vòng duyệt và bảng phân công chuyên viên điều phối theo NCC (11/12/2026).

Người chủ chốt 11/12/2026: đơn KD gửi sang tự gán chuyên viên điều phối, Trưởng bộ phận sản xuất duyệt (Admin sản xuất duyệt
thay). Bỏ bước *Chờ QLSX duyệt* (mã 2) của luồng hai vòng 10/12: đơn còn ở mã 2 về mã 1 *Chờ TBP sản xuất duyệt*; số 2 không
tái dùng.

`tab_production_coordinator_assignment`: một NCC một dòng — người chính, người dự phòng, phòng phụ trách, ghi chú, đang dùng.

Revision ID: qlsx261211b
Revises: qlsx261211a
Create Date: 2026-12-11
"""
from alembic import op
import sqlalchemy as sa

revision = "qlsx261211b"
down_revision = "qlsx261211a"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "tab_production_coordinator_assignment",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("supplier_id", sa.BigInteger(), nullable=False),
        sa.Column("employee_id", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("backup_employee_id", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("department_id", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("note", sa.String(500), nullable=False, server_default=""),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("created_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.UniqueConstraint("supplier_id", name="uq_tab_production_coordinator_assignment_supplier_id"),
    )
    op.create_index("ix_tab_production_coordinator_assignment_employee_id", "tab_production_coordinator_assignment",
                    ["employee_id"])
    order = sa.table("tab_production_order", sa.column("dispatch_status", sa.SmallInteger))
    op.execute(order.update().where(order.c.dispatch_status == 2).values(dispatch_status=1))


def downgrade() -> None:
    op.drop_index("ix_tab_production_coordinator_assignment_employee_id", "tab_production_coordinator_assignment")
    op.drop_table("tab_production_coordinator_assignment")
