"""QLSX 261128 P3 lát 2 (chốt 01/12/2026): phiếu kho mang người lập / bộ phận / chức vụ / trưởng bộ phận / người duyệt / công ty
sở hữu như YCMH, có duyệt của Trưởng bộ phận; thêm phiếu chuyển công ty (công ty chuyển đi, phiếu gây ra, lý do sửa đơn giá).

Phiếu cũ nhận giá trị mặc định (trống / 0): phiếu đã ghi sổ giữ nguyên, phiếu nháp cũ phải chọn công ty + người duyệt trước khi
trình. Viết tay, không autogenerate.

Revision ID: qlsx261201a
Revises: qlsx261130d
Create Date: 2026-12-01
"""
import sqlalchemy as sa
from alembic import op

revision = "qlsx261201a"
down_revision = "qlsx261130d"
branch_labels = None
depends_on = None

_STR = [("requester", 255), ("requester_position", 100), ("department_name", 255), ("head_of_dept", 255),
        ("return_note", 500), ("price_note", 500)]
_INT = ["requester_employee_id", "head_of_dept_id", "approver_user_id", "approved_by", "counter_company_id",
        "source_doc_id"]


def upgrade() -> None:
    op.add_column("tab_stock_txn_type",
                  sa.Column("is_company_transfer", sa.Boolean(), nullable=False, server_default=sa.false()))
    for name, size in _STR:
        op.add_column("tab_stock_doc", sa.Column(name, sa.String(size), nullable=False, server_default=""))
    for name in _INT:
        op.add_column("tab_stock_doc", sa.Column(name, sa.BigInteger(), nullable=False, server_default="0"))
    op.add_column("tab_stock_doc", sa.Column("approved_at", sa.DateTime(), nullable=True))
    op.create_index("ix_tab_stock_doc_requester_employee_id", "tab_stock_doc", ["requester_employee_id"])
    op.create_index("ix_tab_stock_doc_approver_user_id", "tab_stock_doc", ["approver_user_id"])
    op.create_index("ix_tab_stock_doc_source_doc_id", "tab_stock_doc", ["source_doc_id"])


def downgrade() -> None:
    for ix in ("source_doc_id", "approver_user_id", "requester_employee_id"):
        op.drop_index(f"ix_tab_stock_doc_{ix}", table_name="tab_stock_doc")
    op.drop_column("tab_stock_doc", "approved_at")
    for name in reversed(_INT):
        op.drop_column("tab_stock_doc", name)
    for name, _ in reversed(_STR):
        op.drop_column("tab_stock_doc", name)
    op.drop_column("tab_stock_txn_type", "is_company_transfer")
