"""Yêu cầu sản xuất và Đơn hàng sản xuất: chín bảng `tab_production_*`.

Revision ID: sxdh830
Revises: stock829
Create Date: 2026-12-26

Thiết kế: `doc/erp/san-xuat/plans/261225-yeu-cau-va-don-hang-san-xuat/thiet-ke-du-lieu.md` (bản 0.2) mục 4 và mục 8 (index).
Viết tay theo model `app/modules/production/model.py`; chạy lại được (bảng đã có thì bỏ qua). Danh mục bảy bộ phận và các ô nạp
lúc khởi động bằng hàm chỉ chèn thêm, không nằm ở đây.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "sxdh830"
down_revision: Union[str, None] = "stock829"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

#  Thứ tự tạo; xóa thì đi ngược.
TABLES = ("tab_production_request", "tab_production_request_line", "tab_production_order", "tab_production_order_line",
          "tab_production_order_line_request", "tab_production_dept", "tab_production_dept_field", "tab_production_receipt",
          "tab_production_status_log", "tab_production_order_dept_info")


def _audit_cols() -> list[sa.Column]:
    return [
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("created_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.PrimaryKeyConstraint("id"),
    ]


def upgrade() -> None:
    tables = set(sa.inspect(op.get_bind()).get_table_names())
    if "tab_production_request" not in tables:
        op.create_table(
            "tab_production_request",
            sa.Column("code", sa.String(30), nullable=True),
            sa.Column("company_id", sa.BigInteger(), sa.ForeignKey("tab_company.id", ondelete="RESTRICT"), nullable=False),
            sa.Column("brand_id", sa.BigInteger(), sa.ForeignKey("tab_product_brand.id", ondelete="RESTRICT"), nullable=True),
            sa.Column("request_date", sa.Date(), nullable=False),
            sa.Column("requester_id", sa.BigInteger(), sa.ForeignKey("tab_employee.id", ondelete="RESTRICT"), nullable=True),
            sa.Column("department_id", sa.BigInteger(), sa.ForeignKey("tab_department.id", ondelete="RESTRICT"), nullable=True),
            sa.Column("status", sa.SmallInteger(), nullable=False, server_default="10"),
            sa.Column("blocked_mask", sa.SmallInteger(), nullable=False, server_default="0"),
            sa.Column("received_pct", sa.Numeric(5, 2), nullable=False, server_default="0"),
            sa.Column("approved_at", sa.DateTime(), nullable=True),
            sa.Column("note", sa.String(500), nullable=False, server_default=""),
            sa.Column("decision_reason", sa.String(500), nullable=False, server_default=""),
            sa.Column("is_deleted", sa.Boolean(), nullable=False, server_default=sa.text("0")),
            sa.Column("deleted_at", sa.DateTime(), nullable=True),
            sa.Column("deleted_by", sa.BigInteger(), nullable=False, server_default="0"),
            *_audit_cols(),
            sa.UniqueConstraint("code", name="uq_tab_production_request_code"),
        )
        op.create_index("ix_tab_production_request_blocked", "tab_production_request", ["company_id", "blocked_mask"])
        op.create_index("ix_tab_production_request_brand_id", "tab_production_request", ["brand_id"])
        op.create_index("ix_tab_production_request_company_status", "tab_production_request", ["company_id", "status", "request_date"])
        op.create_index("ix_tab_production_request_created_by", "tab_production_request", ["created_by"])
        op.create_index("ix_tab_production_request_dept", "tab_production_request", ["department_id", "request_date"])
        op.create_index("ix_tab_production_request_is_deleted", "tab_production_request", ["is_deleted"])
        op.create_index("ix_tab_production_request_requester", "tab_production_request", ["requester_id", "request_date"])
    if "tab_production_request_line" not in tables:
        op.create_table(
            "tab_production_request_line",
            sa.Column("request_id", sa.BigInteger(), sa.ForeignKey("tab_production_request.id", ondelete="CASCADE"), nullable=False),
            sa.Column("line_no", sa.SmallInteger(), nullable=False),
            sa.Column("product_id", sa.BigInteger(), sa.ForeignKey("tab_product.id", ondelete="RESTRICT"), nullable=False),
            sa.Column("product_code", sa.String(50), nullable=False, server_default=""),
            sa.Column("unit_id", sa.BigInteger(), sa.ForeignKey("tab_unit.id", ondelete="RESTRICT"), nullable=True),
            sa.Column("pack_size", sa.Integer(), nullable=False, server_default="1"),
            sa.Column("qty_carton", sa.Numeric(18, 3), nullable=False, server_default="0"),
            sa.Column("qty", sa.Numeric(18, 3), nullable=False, server_default="0"),
            sa.Column("need_date", sa.Date(), nullable=True),
            sa.Column("wish_processor_id", sa.BigInteger(), sa.ForeignKey("tab_supplier.id", ondelete="RESTRICT"), nullable=True),
            sa.Column("request_kind", sa.String(50), nullable=False, server_default=""),
            sa.Column("bdm_btp_code", sa.String(50), nullable=False, server_default=""),
            sa.Column("label_plan_ref", sa.String(100), nullable=False, server_default=""),
            sa.Column("semi_plan_ref", sa.String(100), nullable=False, server_default=""),
            sa.Column("other_material_note", sa.String(500), nullable=False, server_default=""),
            sa.Column("customer_material_note", sa.String(500), nullable=False, server_default=""),
            sa.Column("label_approval", sa.SmallInteger(), nullable=False, server_default="0"),
            sa.Column("packaging_survey", sa.SmallInteger(), nullable=False, server_default="0"),
            sa.Column("min_sale_price", sa.Numeric(18, 4), nullable=True),
            sa.Column("note", sa.String(500), nullable=False, server_default=""),
            sa.Column("qty_ordered", sa.Numeric(18, 3), nullable=False, server_default="0"),
            sa.Column("qty_produced", sa.Numeric(18, 3), nullable=False, server_default="0"),
            sa.Column("qty_received", sa.Numeric(18, 3), nullable=False, server_default="0"),
            sa.Column("is_open", sa.Boolean(), nullable=False, server_default=sa.text("0")),
            sa.Column("extra", sa.JSON(), nullable=True),
            *_audit_cols(),
            sa.UniqueConstraint("request_id", "line_no", name="uq_tab_production_request_line_no"),
        )
        op.create_index("ix_tab_production_request_line_open", "tab_production_request_line", ["is_open", "need_date"])
        op.create_index("ix_tab_production_request_line_product_code", "tab_production_request_line", ["product_code"])
        op.create_index("ix_tab_production_request_line_product_id", "tab_production_request_line", ["product_id"])
        op.create_index("ix_tab_production_request_line_wish_processor_id", "tab_production_request_line", ["wish_processor_id"])
    if "tab_production_order" not in tables:
        op.create_table(
            "tab_production_order",
            sa.Column("code", sa.String(30), nullable=True),
            sa.Column("company_id", sa.BigInteger(), sa.ForeignKey("tab_company.id", ondelete="RESTRICT"), nullable=False),
            sa.Column("processor_id", sa.BigInteger(), sa.ForeignKey("tab_supplier.id", ondelete="RESTRICT"), nullable=False),
            sa.Column("order_date", sa.Date(), nullable=False),
            sa.Column("owner_id", sa.BigInteger(), sa.ForeignKey("tab_employee.id", ondelete="RESTRICT"), nullable=True),
            sa.Column("approval_state", sa.SmallInteger(), nullable=False, server_default="1"),
            sa.Column("approval_done", sa.SmallInteger(), nullable=False, server_default="0"),
            sa.Column("approval_total", sa.SmallInteger(), nullable=False, server_default="0"),
            sa.Column("approved_at", sa.DateTime(), nullable=True),
            sa.Column("status", sa.SmallInteger(), nullable=False, server_default="10"),
            sa.Column("status_mode", sa.SmallInteger(), nullable=False, server_default="1"),
            sa.Column("status_reason", sa.String(500), nullable=False, server_default=""),
            sa.Column("status_set_by", sa.BigInteger(), sa.ForeignKey("tab_employee.id", ondelete="RESTRICT"), nullable=True),
            sa.Column("status_set_at", sa.DateTime(), nullable=True),
            sa.Column("sent_date", sa.Date(), nullable=True),
            sa.Column("send_delay_days", sa.SmallInteger(), nullable=True),
            sa.Column("material_ready_date", sa.Date(), nullable=True),
            sa.Column("expected_date", sa.Date(), nullable=True),
            sa.Column("last_receipt_date", sa.Date(), nullable=True),
            sa.Column("closed_at", sa.DateTime(), nullable=True),
            sa.Column("close_reason", sa.String(500), nullable=False, server_default=""),
            sa.Column("plan_change_note", sa.String(1000), nullable=False, server_default=""),
            sa.Column("processor_note", sa.String(500), nullable=False, server_default=""),
            sa.Column("note", sa.String(500), nullable=False, server_default=""),
            sa.Column("split_from_id", sa.BigInteger(), sa.ForeignKey("tab_production_order.id", ondelete="RESTRICT"), nullable=True),
            sa.Column("line_count", sa.SmallInteger(), nullable=False, server_default="0"),
            sa.Column("qty_ordered_total", sa.Numeric(18, 3), nullable=False, server_default="0"),
            sa.Column("qty_produced_total", sa.Numeric(18, 3), nullable=False, server_default="0"),
            sa.Column("qty_received_total", sa.Numeric(18, 3), nullable=False, server_default="0"),
            sa.Column("amount_payable", sa.Numeric(18, 2), nullable=False, server_default="0"),
            sa.Column("amount_paid", sa.Numeric(18, 2), nullable=False, server_default="0"),
            sa.Column("is_deleted", sa.Boolean(), nullable=False, server_default=sa.text("0")),
            sa.Column("deleted_at", sa.DateTime(), nullable=True),
            sa.Column("deleted_by", sa.BigInteger(), nullable=False, server_default="0"),
            *_audit_cols(),
            sa.UniqueConstraint("code", name="uq_tab_production_order_code"),
        )
        op.create_index("ix_tab_production_order_approval", "tab_production_order", ["approval_state", "order_date"])
        op.create_index("ix_tab_production_order_company_status", "tab_production_order", ["company_id", "status", "order_date"])
        op.create_index("ix_tab_production_order_created_by", "tab_production_order", ["created_by"])
        op.create_index("ix_tab_production_order_expected", "tab_production_order", ["expected_date"])
        op.create_index("ix_tab_production_order_is_deleted", "tab_production_order", ["is_deleted"])
        op.create_index("ix_tab_production_order_owner", "tab_production_order", ["owner_id", "status"])
        op.create_index("ix_tab_production_order_processor", "tab_production_order", ["processor_id", "order_date"])
        op.create_index("ix_tab_production_order_send_delay", "tab_production_order", ["send_delay_days"])
        op.create_index("ix_tab_production_order_sent", "tab_production_order", ["sent_date", "order_date"])
        op.create_index("ix_tab_production_order_split_from_id", "tab_production_order", ["split_from_id"])
        op.create_index("ix_tab_production_order_status_mode", "tab_production_order", ["status_mode"])
    if "tab_production_order_line" not in tables:
        op.create_table(
            "tab_production_order_line",
            sa.Column("order_id", sa.BigInteger(), sa.ForeignKey("tab_production_order.id", ondelete="CASCADE"), nullable=False),
            sa.Column("line_no", sa.SmallInteger(), nullable=False),
            sa.Column("product_id", sa.BigInteger(), sa.ForeignKey("tab_product.id", ondelete="RESTRICT"), nullable=False),
            sa.Column("product_code", sa.String(50), nullable=False, server_default=""),
            sa.Column("brand_id", sa.BigInteger(), sa.ForeignKey("tab_product_brand.id", ondelete="RESTRICT"), nullable=True),
            sa.Column("unit_id", sa.BigInteger(), sa.ForeignKey("tab_unit.id", ondelete="RESTRICT"), nullable=True),
            sa.Column("pack_size", sa.Integer(), nullable=False, server_default="1"),
            sa.Column("qty_ordered", sa.Numeric(18, 3), nullable=False, server_default="0"),
            sa.Column("qty_sample", sa.Numeric(18, 3), nullable=False, server_default="0"),
            sa.Column("unit_price", sa.Numeric(18, 4), nullable=True),
            sa.Column("qty_produced", sa.Numeric(18, 3), nullable=False, server_default="0"),
            sa.Column("qty_invoiced", sa.Numeric(18, 3), nullable=False, server_default="0"),
            sa.Column("qty_received", sa.Numeric(18, 3), nullable=False, server_default="0"),
            sa.Column("qty_returned", sa.Numeric(18, 3), nullable=False, server_default="0"),
            sa.Column("note", sa.String(500), nullable=False, server_default=""),
            sa.Column("extra", sa.JSON(), nullable=True),
            *_audit_cols(),
            sa.UniqueConstraint("order_id", "line_no", name="uq_tab_production_order_line_no"),
        )
        op.create_index("ix_tab_production_order_line_product_code", "tab_production_order_line", ["product_code"])
        op.create_index("ix_tab_production_order_line_product_id", "tab_production_order_line", ["product_id"])
    if "tab_production_order_line_request" not in tables:
        op.create_table(
            "tab_production_order_line_request",
            sa.Column("order_line_id", sa.BigInteger(), sa.ForeignKey("tab_production_order_line.id", ondelete="CASCADE"), nullable=False),
            sa.Column("request_line_id", sa.BigInteger(), sa.ForeignKey("tab_production_request_line.id", ondelete="RESTRICT"), nullable=False),
            sa.Column("qty", sa.Numeric(18, 3), nullable=False, server_default="0"),
            *_audit_cols(),
            sa.UniqueConstraint("order_line_id", "request_line_id", name="uq_tab_production_order_line_request"),
        )
        op.create_index("ix_tab_production_order_line_request_request_line_id", "tab_production_order_line_request", ["request_line_id"])
    if "tab_production_dept" not in tables:
        op.create_table(
            "tab_production_dept",
            sa.Column("code", sa.String(20), nullable=False),
            sa.Column("name", sa.String(100), nullable=False),
            sa.Column("stage", sa.SmallInteger(), nullable=False),
            sa.Column("state_set", sa.SmallInteger(), nullable=False),
            sa.Column("sort_order", sa.SmallInteger(), nullable=False, server_default="0"),
            sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("1")),
            *_audit_cols(),
            sa.UniqueConstraint("code", name="uq_tab_production_dept_code"),
        )
    if "tab_production_dept_field" not in tables:
        op.create_table(
            "tab_production_dept_field",
            sa.Column("dept_id", sa.BigInteger(), sa.ForeignKey("tab_production_dept.id", ondelete="RESTRICT"), nullable=False),
            sa.Column("field_key", sa.String(50), nullable=False),
            sa.Column("label", sa.String(150), nullable=False),
            sa.Column("data_type", sa.SmallInteger(), nullable=False),
            sa.Column("options", sa.JSON(), nullable=True),
            sa.Column("sort_order", sa.SmallInteger(), nullable=False, server_default="0"),
            sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("1")),
            *_audit_cols(),
            sa.UniqueConstraint("dept_id", "field_key", name="uq_tab_production_dept_field_key"),
        )
    if "tab_production_receipt" not in tables:
        op.create_table(
            "tab_production_receipt",
            sa.Column("order_id", sa.BigInteger(), sa.ForeignKey("tab_production_order.id", ondelete="RESTRICT"), nullable=False),
            sa.Column("order_line_id", sa.BigInteger(), sa.ForeignKey("tab_production_order_line.id", ondelete="RESTRICT"), nullable=False),
            sa.Column("receipt_no", sa.SmallInteger(), nullable=False),
            sa.Column("kind", sa.SmallInteger(), nullable=False),
            sa.Column("doc_date", sa.Date(), nullable=False),
            sa.Column("qty", sa.Numeric(18, 3), nullable=False, server_default="0"),
            sa.Column("from_warehouse_id", sa.BigInteger(), sa.ForeignKey("tab_warehouse.id", ondelete="RESTRICT"), nullable=True),
            sa.Column("to_warehouse_id", sa.BigInteger(), sa.ForeignKey("tab_warehouse.id", ondelete="RESTRICT"), nullable=True),
            sa.Column("lot_no", sa.String(50), nullable=False, server_default=""),
            sa.Column("mfg_date", sa.Date(), nullable=True),
            sa.Column("exp_date", sa.Date(), nullable=True),
            sa.Column("invoice_no", sa.String(255), nullable=False, server_default=""),
            sa.Column("invoice_date", sa.Date(), nullable=True),
            sa.Column("lab_request_code", sa.String(50), nullable=False, server_default=""),
            sa.Column("lab_sent_date", sa.Date(), nullable=True),
            sa.Column("lab_reply_date", sa.Date(), nullable=True),
            sa.Column("lab_result", sa.SmallInteger(), nullable=False, server_default="0"),
            sa.Column("lab_resolved", sa.Boolean(), nullable=False, server_default=sa.text("0")),
            sa.Column("vehicle_no", sa.String(30), nullable=False, server_default=""),
            sa.Column("driver_name", sa.String(100), nullable=False, server_default=""),
            sa.Column("note", sa.String(500), nullable=False, server_default=""),
            sa.Column("is_cancelled", sa.Boolean(), nullable=False, server_default=sa.text("0")),
            sa.Column("state", sa.SmallInteger(), nullable=False, server_default="1"),
            sa.Column("posted_qty", sa.Numeric(18, 3), nullable=False, server_default="0"),
            sa.Column("stock_doc_id", sa.BigInteger(), sa.ForeignKey("tab_stock_doc.id", ondelete="RESTRICT"), nullable=True),
            sa.Column("sync_error", sa.String(500), nullable=False, server_default=""),
            *_audit_cols(),
        )
        op.create_index("ix_tab_production_receipt_doc_date", "tab_production_receipt", ["doc_date"])
        op.create_index("ix_tab_production_receipt_invoice_no", "tab_production_receipt", ["invoice_no"])
        op.create_index("ix_tab_production_receipt_line", "tab_production_receipt", ["order_line_id", "receipt_no"])
        op.create_index("ix_tab_production_receipt_lot_no", "tab_production_receipt", ["lot_no"])
        op.create_index("ix_tab_production_receipt_order", "tab_production_receipt", ["order_id", "doc_date"])
        op.create_index("ix_tab_production_receipt_state", "tab_production_receipt", ["state"])
        op.create_index("ix_tab_production_receipt_stock_doc_id", "tab_production_receipt", ["stock_doc_id"])
    if "tab_production_status_log" not in tables:
        op.create_table(
            "tab_production_status_log",
            sa.Column("order_id", sa.BigInteger(), sa.ForeignKey("tab_production_order.id", ondelete="CASCADE"), nullable=False),
            sa.Column("from_status", sa.SmallInteger(), nullable=False, server_default="0"),
            sa.Column("to_status", sa.SmallInteger(), nullable=False),
            sa.Column("mode", sa.SmallInteger(), nullable=False),
            sa.Column("reason", sa.String(500), nullable=False, server_default=""),
            sa.Column("actor_id", sa.BigInteger(), sa.ForeignKey("tab_employee.id", ondelete="RESTRICT"), nullable=True),
            *_audit_cols(),
        )
        op.create_index("ix_tab_production_status_log_order", "tab_production_status_log", ["order_id", "created_at"])
        op.create_index("ix_tab_production_status_log_to", "tab_production_status_log", ["to_status", "created_at"])
    if "tab_production_order_dept_info" not in tables:
        op.create_table(
            "tab_production_order_dept_info",
            sa.Column("order_line_id", sa.BigInteger(), sa.ForeignKey("tab_production_order_line.id", ondelete="CASCADE"), nullable=False),
            sa.Column("dept_id", sa.BigInteger(), sa.ForeignKey("tab_production_dept.id", ondelete="RESTRICT"), nullable=False),
            sa.Column("state", sa.SmallInteger(), nullable=False, server_default="0"),
            sa.Column("ready_date_internal", sa.Date(), nullable=True),
            sa.Column("ready_date_tax", sa.Date(), nullable=True),
            sa.Column("data", sa.JSON(), nullable=True),
            sa.Column("locked_at", sa.DateTime(), nullable=True),
            *_audit_cols(),
            sa.UniqueConstraint("order_line_id", "dept_id", name="uq_tab_production_order_dept_info"),
        )
        op.create_index("ix_tab_production_order_dept_info_state", "tab_production_order_dept_info", ["dept_id", "state"])


def downgrade() -> None:
    tables = set(sa.inspect(op.get_bind()).get_table_names())
    for name in reversed(TABLES):
        if name in tables:
            op.drop_table(name)
