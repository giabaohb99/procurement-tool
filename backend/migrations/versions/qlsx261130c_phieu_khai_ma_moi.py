"""QLSX đợt đầu (kế hoạch 261128 P2, CN-SX-03): phiếu khai mã mới có duyệt `tab_item_code_request`.

Viết tay, không autogenerate (DB local lệch sẵn nhiều chỗ không liên quan).

Revision ID: qlsx261130c
Revises: qlsx261130b
Create Date: 2026-11-30
"""
import sqlalchemy as sa
from alembic import op

revision = "qlsx261130c"
down_revision = "qlsx261130b"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "tab_item_code_request",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("code", sa.String(30), nullable=False),
        sa.Column("code_type_id", sa.BigInteger(), nullable=False),
        sa.Column("proposed_code", sa.String(50), nullable=False, server_default=""),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("invoice_name", sa.String(255), nullable=False, server_default=""),
        sa.Column("unit", sa.String(25), nullable=False, server_default=""),
        sa.Column("hh_code", sa.String(50), nullable=False, server_default=""),
        sa.Column("attributes", sa.JSON(), nullable=True),
        sa.Column("reason_kind", sa.SmallInteger(), nullable=False, server_default="1"),
        sa.Column("note", sa.String(500), nullable=False, server_default=""),
        sa.Column("status", sa.SmallInteger(), nullable=False, server_default="1"),
        sa.Column("requester_employee_id", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("department_id", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("company_id", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("approval_instance_id", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("decision_note", sa.String(500), nullable=False, server_default=""),
        sa.Column("misa_code", sa.String(50), nullable=False, server_default=""),
        sa.Column("misa_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("misa_at", sa.DateTime(), nullable=True),
        sa.Column("product_id", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now()),
        sa.Column("created_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now()),
        sa.Column("updated_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("is_deleted", sa.Boolean(), nullable=False, server_default=sa.text("0")),
        sa.Column("deleted_at", sa.DateTime(), nullable=True),
        sa.Column("deleted_by", sa.BigInteger(), nullable=False, server_default="0"),
    )
    op.create_index("ix_tab_item_code_request_code", "tab_item_code_request", ["code"], unique=True)
    for col in ("code_type_id", "status", "department_id", "company_id", "is_deleted"):
        op.create_index(f"ix_tab_item_code_request_{col}", "tab_item_code_request", [col])


def downgrade() -> None:
    op.drop_table("tab_item_code_request")
