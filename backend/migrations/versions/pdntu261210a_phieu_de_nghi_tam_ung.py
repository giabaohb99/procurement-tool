"""Phiếu đề nghị tạm ứng thu mua (PĐNTU) và bảng cấn trừ tạm ứng vào phiếu đề nghị thanh toán.

Ba bảng mới, không đụng bảng cũ: `tab_advance_request` (đầu phiếu, xóa mềm), `tab_advance_request_line` (khoản chi phí theo
dòng hàng của đơn), `tab_payment_request_advance` (phần tạm ứng cấn trừ trên một phiếu đề nghị thanh toán).

Revision ID: pdntu261210a
Revises: qlsx261208b
Create Date: 2026-12-10
"""
from alembic import op
import sqlalchemy as sa

revision = "pdntu261210a"
down_revision = "qlsx261208b"
branch_labels = None
depends_on = None


def _audit_columns() -> list:
    return [
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now()),
        sa.Column("created_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now()),
        sa.Column("updated_by", sa.BigInteger(), nullable=False, server_default="0"),
    ]


def upgrade() -> None:
    op.create_table(
        "tab_advance_request",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("code", sa.String(50), nullable=False, server_default=""),
        sa.Column("po_id", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("po_code", sa.String(50), nullable=False, server_default=""),
        sa.Column("supplier_code", sa.String(50), nullable=False, server_default=""),
        sa.Column("supplier_name", sa.String(255), nullable=False, server_default=""),
        sa.Column("company_id", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("department_id", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("request_date", sa.String(10), nullable=False, server_default=""),
        sa.Column("content", sa.Text(), nullable=True),
        sa.Column("payment_method", sa.SmallInteger(), nullable=False, server_default="1"),
        sa.Column("bank_account_name", sa.String(255), nullable=False, server_default=""),
        sa.Column("bank_account_no", sa.String(50), nullable=False, server_default=""),
        sa.Column("bank_name", sa.String(255), nullable=False, server_default=""),
        sa.Column("total", sa.Numeric(18, 2), nullable=False, server_default="0"),
        sa.Column("note", sa.Text(), nullable=True),
        sa.Column("reject_reason", sa.Text(), nullable=True),
        sa.Column("status", sa.SmallInteger(), nullable=False, server_default="1"),
        sa.Column("approved_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("approved_at", sa.DateTime(), nullable=True),
        sa.Column("paid_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("paid_at", sa.DateTime(), nullable=True),
        sa.Column("is_deleted", sa.Boolean(), nullable=False, server_default=sa.text("0")),
        sa.Column("deleted_at", sa.DateTime(), nullable=True),
        sa.Column("deleted_by", sa.BigInteger(), nullable=False, server_default="0"),
        *_audit_columns(),
    )
    for col in ("code", "po_id", "po_code", "company_id", "department_id", "status", "is_deleted"):
        op.create_index(f"ix_tab_advance_request_{col}", "tab_advance_request", [col])

    op.create_table(
        "tab_advance_request_line",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("request_id", sa.BigInteger(), nullable=False),
        sa.Column("po_item_id", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("product_code", sa.String(50), nullable=False, server_default=""),
        sa.Column("product_name", sa.String(255), nullable=False, server_default=""),
        sa.Column("description", sa.String(355), nullable=False, server_default=""),
        sa.Column("amount", sa.Numeric(18, 2), nullable=False, server_default="0"),
        sa.Column("note", sa.String(355), nullable=False, server_default=""),
        *_audit_columns(),
    )
    op.create_index("ix_tab_advance_request_line_request_id", "tab_advance_request_line", ["request_id"])
    op.create_index("ix_tab_advance_request_line_po_item_id", "tab_advance_request_line", ["po_item_id"])

    op.create_table(
        "tab_payment_request_advance",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("payment_request_id", sa.BigInteger(), nullable=False),
        sa.Column("advance_id", sa.BigInteger(), nullable=False),
        sa.Column("amount", sa.Numeric(18, 2), nullable=False, server_default="0"),
        *_audit_columns(),
    )
    op.create_index("ix_tab_payment_request_advance_payment_request_id", "tab_payment_request_advance",
                    ["payment_request_id"])
    op.create_index("ix_tab_payment_request_advance_advance_id", "tab_payment_request_advance", ["advance_id"])


def downgrade() -> None:
    op.drop_table("tab_payment_request_advance")
    op.drop_table("tab_advance_request_line")
    op.drop_table("tab_advance_request")
