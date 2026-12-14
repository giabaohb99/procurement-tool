"""Kế hoạch 261207 P8–P15: khách hàng, đơn hàng CRM, đơn sản xuất, lệnh gia công, báo có hàng, KTCL; nguồn của phiếu kho.

Revision ID: qlsx261207a
Revises: qlsx261201a
Create Date: 2026-12-07
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql  # noqa: F401

revision = "qlsx261207a"
down_revision = "qlsx261201a"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table('tab_customer',
    sa.Column('code', sa.String(length=30), nullable=False),
    sa.Column('name', sa.String(length=255), nullable=False),
    sa.Column('short_name', sa.String(length=100), nullable=False),
    sa.Column('customer_type', sa.SmallInteger(), nullable=False),
    sa.Column('customer_group', sa.SmallInteger(), nullable=False),
    sa.Column('internal_company_id', sa.BigInteger(), nullable=False),
    sa.Column('tax_code', sa.String(length=30), nullable=False),
    sa.Column('address', sa.String(length=500), nullable=False),
    sa.Column('phone', sa.String(length=30), nullable=False),
    sa.Column('email', sa.String(length=255), nullable=False),
    sa.Column('owner_user_id', sa.BigInteger(), nullable=False),
    sa.Column('department_id', sa.BigInteger(), nullable=False),
    sa.Column('company_id', sa.BigInteger(), nullable=False),
    sa.Column('brand', sa.String(length=100), nullable=False),
    sa.Column('credit_limit', sa.Numeric(precision=18, scale=2), nullable=False),
    sa.Column('payment_days', sa.Integer(), nullable=False),
    sa.Column('note', sa.String(length=500), nullable=False),
    sa.Column('is_active', sa.Boolean(), nullable=False),
    sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('created_by', sa.BigInteger(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_by', sa.BigInteger(), nullable=False),
    sa.Column('is_deleted', sa.Boolean(), server_default=sa.text('0'), nullable=False),
    sa.Column('deleted_at', sa.DateTime(), nullable=True),
    sa.Column('deleted_by', sa.BigInteger(), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('code')
    )
    op.create_table('tab_customer_address',
    sa.Column('customer_id', sa.BigInteger(), nullable=False),
    sa.Column('label', sa.String(length=100), nullable=False),
    sa.Column('receiver', sa.String(length=255), nullable=False),
    sa.Column('phone', sa.String(length=30), nullable=False),
    sa.Column('address', sa.String(length=500), nullable=False),
    sa.Column('is_default', sa.Boolean(), nullable=False),
    sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('created_by', sa.BigInteger(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_by', sa.BigInteger(), nullable=False),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_table('tab_customer_contact',
    sa.Column('customer_id', sa.BigInteger(), nullable=False),
    sa.Column('name', sa.String(length=255), nullable=False),
    sa.Column('position', sa.String(length=100), nullable=False),
    sa.Column('phone', sa.String(length=30), nullable=False),
    sa.Column('email', sa.String(length=255), nullable=False),
    sa.Column('is_primary', sa.Boolean(), nullable=False),
    sa.Column('note', sa.String(length=500), nullable=False),
    sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('created_by', sa.BigInteger(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_by', sa.BigInteger(), nullable=False),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_table('tab_outsource_order',
    sa.Column('code', sa.String(length=30), nullable=False),
    sa.Column('source', sa.SmallInteger(), nullable=False),
    sa.Column('production_order_id', sa.BigInteger(), nullable=False),
    sa.Column('production_order_line_id', sa.BigInteger(), nullable=False),
    sa.Column('production_order_code', sa.String(length=30), nullable=False),
    sa.Column('company_id', sa.BigInteger(), nullable=False),
    sa.Column('supplier_id', sa.BigInteger(), nullable=False),
    sa.Column('supplier_warehouse_code', sa.String(length=50), nullable=False),
    sa.Column('product_code', sa.String(length=50), nullable=False),
    sa.Column('product_name', sa.String(length=255), nullable=False),
    sa.Column('unit', sa.String(length=25), nullable=False),
    sa.Column('carton_qty', sa.Integer(), nullable=False),
    sa.Column('qty', sa.Numeric(precision=18, scale=3), nullable=False),
    sa.Column('qty_sample', sa.Numeric(precision=18, scale=3), nullable=False),
    sa.Column('formula', sa.String(length=100), nullable=False),
    sa.Column('color', sa.String(length=100), nullable=False),
    sa.Column('kind', sa.SmallInteger(), nullable=False),
    sa.Column('priority', sa.SmallInteger(), nullable=False),
    sa.Column('status', sa.SmallInteger(), nullable=False),
    sa.Column('due_date', sa.Date(), nullable=True),
    sa.Column('sent_at', sa.DateTime(), nullable=True),
    sa.Column('supplier_confirmed_at', sa.Date(), nullable=True),
    sa.Column('expected_date', sa.Date(), nullable=True),
    sa.Column('finished_date', sa.Date(), nullable=True),
    sa.Column('qty_produced', sa.Numeric(precision=18, scale=3), nullable=False),
    sa.Column('qty_stocked', sa.Numeric(precision=18, scale=3), nullable=False),
    sa.Column('qty_defect', sa.Numeric(precision=18, scale=3), nullable=False),
    sa.Column('progress_note', sa.String(length=500), nullable=False),
    sa.Column('note', sa.String(length=500), nullable=False),
    sa.Column('cancel_reason', sa.String(length=500), nullable=False),
    sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('created_by', sa.BigInteger(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_by', sa.BigInteger(), nullable=False),
    sa.Column('is_deleted', sa.Boolean(), server_default=sa.text('0'), nullable=False),
    sa.Column('deleted_at', sa.DateTime(), nullable=True),
    sa.Column('deleted_by', sa.BigInteger(), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('code')
    )
    op.create_table('tab_outsource_order_material',
    sa.Column('order_id', sa.BigInteger(), nullable=False),
    sa.Column('material_code', sa.String(length=50), nullable=False),
    sa.Column('material_name', sa.String(length=255), nullable=False),
    sa.Column('unit', sa.String(length=25), nullable=False),
    sa.Column('role', sa.String(length=50), nullable=False),
    sa.Column('qty_per_unit', sa.Numeric(precision=18, scale=6), nullable=False),
    sa.Column('supply_source', sa.SmallInteger(), nullable=False),
    sa.Column('qty_required', sa.Numeric(precision=18, scale=3), nullable=False),
    sa.Column('qty_requested', sa.Numeric(precision=18, scale=3), nullable=False),
    sa.Column('qty_transferred', sa.Numeric(precision=18, scale=3), nullable=False),
    sa.Column('qty_consumed', sa.Numeric(precision=18, scale=3), nullable=False),
    sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('created_by', sa.BigInteger(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_by', sa.BigInteger(), nullable=False),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_table('tab_outsource_receipt',
    sa.Column('order_id', sa.BigInteger(), nullable=False),
    sa.Column('code', sa.String(length=30), nullable=False),
    sa.Column('report_date', sa.Date(), nullable=False),
    sa.Column('qty', sa.Numeric(precision=18, scale=3), nullable=False),
    sa.Column('qty_carton', sa.Numeric(precision=18, scale=3), nullable=False),
    sa.Column('lot_no', sa.String(length=50), nullable=False),
    sa.Column('mfg_date', sa.Date(), nullable=True),
    sa.Column('expiry_date', sa.Date(), nullable=True),
    sa.Column('note', sa.String(length=500), nullable=False),
    sa.Column('qc_status', sa.SmallInteger(), nullable=False),
    sa.Column('qty_passed', sa.Numeric(precision=18, scale=3), nullable=False),
    sa.Column('qty_failed', sa.Numeric(precision=18, scale=3), nullable=False),
    sa.Column('qty_stocked', sa.Numeric(precision=18, scale=3), nullable=False),
    sa.Column('stock_warehouse_code', sa.String(length=50), nullable=False),
    sa.Column('stocked_at', sa.DateTime(), nullable=True),
    sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('created_by', sa.BigInteger(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_by', sa.BigInteger(), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('code')
    )
    op.create_table('tab_production_material_request',
    sa.Column('order_id', sa.BigInteger(), nullable=False),
    sa.Column('material_code', sa.String(length=50), nullable=False),
    sa.Column('pr_id', sa.BigInteger(), nullable=False),
    sa.Column('pr_item_id', sa.BigInteger(), nullable=False),
    sa.Column('qty', sa.Numeric(precision=18, scale=3), nullable=False),
    sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('created_by', sa.BigInteger(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_by', sa.BigInteger(), nullable=False),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_table('tab_production_order',
    sa.Column('code', sa.String(length=30), nullable=False),
    sa.Column('sales_order_id', sa.BigInteger(), nullable=False),
    sa.Column('sales_order_code', sa.String(length=30), nullable=False),
    sa.Column('customer_id', sa.BigInteger(), nullable=False),
    sa.Column('customer_name', sa.String(length=255), nullable=False),
    sa.Column('company_id', sa.BigInteger(), nullable=False),
    sa.Column('department_id', sa.BigInteger(), nullable=False),
    sa.Column('production_due', sa.Date(), nullable=True),
    sa.Column('received_at', sa.DateTime(), nullable=True),
    sa.Column('confirm_status', sa.SmallInteger(), nullable=False),
    sa.Column('production_status', sa.SmallInteger(), nullable=False),
    sa.Column('all_orders_created', sa.Boolean(), nullable=False),
    sa.Column('supplier_id', sa.BigInteger(), nullable=False),
    sa.Column('suggested_supplier_id', sa.BigInteger(), nullable=False),
    sa.Column('confirmed_by', sa.BigInteger(), nullable=False),
    sa.Column('confirmed_at', sa.DateTime(), nullable=True),
    sa.Column('reject_reason', sa.String(length=500), nullable=False),
    sa.Column('cancel_reason', sa.String(length=500), nullable=False),
    sa.Column('note', sa.String(length=500), nullable=False),
    sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('created_by', sa.BigInteger(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_by', sa.BigInteger(), nullable=False),
    sa.Column('is_deleted', sa.Boolean(), server_default=sa.text('0'), nullable=False),
    sa.Column('deleted_at', sa.DateTime(), nullable=True),
    sa.Column('deleted_by', sa.BigInteger(), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('code')
    )
    op.create_table('tab_production_order_check',
    sa.Column('order_id', sa.BigInteger(), nullable=False),
    sa.Column('check_group', sa.SmallInteger(), nullable=False),
    sa.Column('status', sa.SmallInteger(), nullable=False),
    sa.Column('note', sa.String(length=500), nullable=False),
    sa.Column('data', sa.JSON(), nullable=False),
    sa.Column('checked_by', sa.BigInteger(), nullable=False),
    sa.Column('checked_at', sa.DateTime(), nullable=True),
    sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('created_by', sa.BigInteger(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_by', sa.BigInteger(), nullable=False),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_table('tab_production_order_line',
    sa.Column('order_id', sa.BigInteger(), nullable=False),
    sa.Column('sales_order_line_id', sa.BigInteger(), nullable=False),
    sa.Column('line_no', sa.Integer(), nullable=False),
    sa.Column('product_code', sa.String(length=50), nullable=False),
    sa.Column('product_name', sa.String(length=255), nullable=False),
    sa.Column('unit', sa.String(length=25), nullable=False),
    sa.Column('qty_ordered', sa.Numeric(precision=18, scale=3), nullable=False),
    sa.Column('qty_sample', sa.Numeric(precision=18, scale=3), nullable=False),
    sa.Column('qty_reserved', sa.Numeric(precision=18, scale=3), nullable=False),
    sa.Column('reserve_warehouse_code', sa.String(length=50), nullable=False),
    sa.Column('reserve_released', sa.Boolean(), nullable=False),
    sa.Column('qty_needed', sa.Numeric(precision=18, scale=3), nullable=False),
    sa.Column('qty_planned', sa.Numeric(precision=18, scale=3), nullable=False),
    sa.Column('qty_produced', sa.Numeric(precision=18, scale=3), nullable=False),
    sa.Column('qty_stocked', sa.Numeric(precision=18, scale=3), nullable=False),
    sa.Column('sample_note', sa.String(length=500), nullable=False),
    sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('created_by', sa.BigInteger(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_by', sa.BigInteger(), nullable=False),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_table('tab_qc_inspection',
    sa.Column('request_id', sa.BigInteger(), nullable=False),
    sa.Column('code', sa.String(length=30), nullable=False),
    sa.Column('inspected_at', sa.Date(), nullable=False),
    sa.Column('inspector_user_id', sa.BigInteger(), nullable=False),
    sa.Column('status', sa.SmallInteger(), nullable=False),
    sa.Column('qty_received', sa.Numeric(precision=18, scale=3), nullable=False),
    sa.Column('qty_passed', sa.Numeric(precision=18, scale=3), nullable=False),
    sa.Column('qty_failed', sa.Numeric(precision=18, scale=3), nullable=False),
    sa.Column('accessories_ok', sa.Boolean(), nullable=False),
    sa.Column('appearance_ok', sa.Boolean(), nullable=False),
    sa.Column('documents_match', sa.Boolean(), nullable=False),
    sa.Column('lot_no', sa.String(length=50), nullable=False),
    sa.Column('mfg_date', sa.Date(), nullable=True),
    sa.Column('expiry_date', sa.Date(), nullable=True),
    sa.Column('sample_qty', sa.Numeric(precision=18, scale=3), nullable=False),
    sa.Column('sample_failed', sa.Numeric(precision=18, scale=3), nullable=False),
    sa.Column('criteria', sa.JSON(), nullable=False),
    sa.Column('conclusion', sa.SmallInteger(), nullable=False),
    sa.Column('accept_stock', sa.Boolean(), nullable=False),
    sa.Column('defect_reason', sa.String(length=500), nullable=False),
    sa.Column('note', sa.String(length=500), nullable=False),
    sa.Column('completed_at', sa.DateTime(), nullable=True),
    sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('created_by', sa.BigInteger(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_by', sa.BigInteger(), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('code')
    )
    op.create_table('tab_qc_request',
    sa.Column('code', sa.String(length=30), nullable=False),
    sa.Column('kind', sa.SmallInteger(), nullable=False),
    sa.Column('company_id', sa.BigInteger(), nullable=False),
    sa.Column('outsource_order_id', sa.BigInteger(), nullable=False),
    sa.Column('receipt_id', sa.BigInteger(), nullable=False),
    sa.Column('product_code', sa.String(length=50), nullable=False),
    sa.Column('product_name', sa.String(length=255), nullable=False),
    sa.Column('qty_requested', sa.Numeric(precision=18, scale=3), nullable=False),
    sa.Column('due_date', sa.Date(), nullable=True),
    sa.Column('assignee_user_id', sa.BigInteger(), nullable=False),
    sa.Column('priority', sa.SmallInteger(), nullable=False),
    sa.Column('multi_inspection', sa.Boolean(), nullable=False),
    sa.Column('status', sa.SmallInteger(), nullable=False),
    sa.Column('note', sa.String(length=500), nullable=False),
    sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('created_by', sa.BigInteger(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_by', sa.BigInteger(), nullable=False),
    sa.Column('is_deleted', sa.Boolean(), server_default=sa.text('0'), nullable=False),
    sa.Column('deleted_at', sa.DateTime(), nullable=True),
    sa.Column('deleted_by', sa.BigInteger(), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('code')
    )
    op.create_table('tab_sales_approval_limit',
    sa.Column('user_id', sa.BigInteger(), nullable=False),
    sa.Column('max_amount', sa.Numeric(precision=18, scale=2), nullable=False),
    sa.Column('note', sa.String(length=500), nullable=False),
    sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('created_by', sa.BigInteger(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_by', sa.BigInteger(), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('user_id')
    )
    op.create_table('tab_sales_order',
    sa.Column('code', sa.String(length=30), nullable=False),
    sa.Column('order_date', sa.Date(), nullable=False),
    sa.Column('status', sa.SmallInteger(), nullable=False),
    sa.Column('order_type', sa.SmallInteger(), nullable=False),
    sa.Column('description', sa.String(length=500), nullable=False),
    sa.Column('customer_id', sa.BigInteger(), nullable=False),
    sa.Column('customer_code', sa.String(length=30), nullable=False),
    sa.Column('customer_name', sa.String(length=255), nullable=False),
    sa.Column('contact_id', sa.BigInteger(), nullable=False),
    sa.Column('contact_name', sa.String(length=255), nullable=False),
    sa.Column('agent_customer_id', sa.BigInteger(), nullable=False),
    sa.Column('parent_order_id', sa.BigInteger(), nullable=False),
    sa.Column('product_category', sa.String(length=100), nullable=False),
    sa.Column('customer_po', sa.String(length=100), nullable=False),
    sa.Column('external_ref', sa.String(length=100), nullable=False),
    sa.Column('company_id', sa.BigInteger(), nullable=False),
    sa.Column('department_id', sa.BigInteger(), nullable=False),
    sa.Column('department_name', sa.String(length=255), nullable=False),
    sa.Column('owner_user_id', sa.BigInteger(), nullable=False),
    sa.Column('requester', sa.String(length=255), nullable=False),
    sa.Column('requester_employee_id', sa.BigInteger(), nullable=False),
    sa.Column('currency', sa.String(length=10), nullable=False),
    sa.Column('exchange_rate', sa.Numeric(precision=18, scale=4), nullable=False),
    sa.Column('amount_fc', sa.Numeric(precision=18, scale=2), nullable=False),
    sa.Column('amount', sa.Numeric(precision=18, scale=2), nullable=False),
    sa.Column('discount_amount', sa.Numeric(precision=18, scale=2), nullable=False),
    sa.Column('vat_amount', sa.Numeric(precision=18, scale=2), nullable=False),
    sa.Column('settlement_amount', sa.Numeric(precision=18, scale=2), nullable=False),
    sa.Column('payment_term', sa.SmallInteger(), nullable=False),
    sa.Column('payment_days', sa.Integer(), nullable=False),
    sa.Column('payment_due', sa.Date(), nullable=True),
    sa.Column('paid_amount', sa.Numeric(precision=18, scale=2), nullable=False),
    sa.Column('delivery_due', sa.Date(), nullable=True),
    sa.Column('production_due', sa.Date(), nullable=True),
    sa.Column('receiver_name', sa.String(length=255), nullable=False),
    sa.Column('receiver_phone', sa.String(length=30), nullable=False),
    sa.Column('delivery_address', sa.String(length=500), nullable=False),
    sa.Column('approver_user_id', sa.BigInteger(), nullable=False),
    sa.Column('approved_by', sa.BigInteger(), nullable=False),
    sa.Column('approved_at', sa.DateTime(), nullable=True),
    sa.Column('return_note', sa.String(length=500), nullable=False),
    sa.Column('cancel_reason', sa.String(length=500), nullable=False),
    sa.Column('production_request_status', sa.SmallInteger(), nullable=False),
    sa.Column('production_status', sa.SmallInteger(), nullable=False),
    sa.Column('production_reject_reason', sa.String(length=500), nullable=False),
    sa.Column('production_order_id', sa.BigInteger(), nullable=False),
    sa.Column('production_requested_at', sa.DateTime(), nullable=True),
    sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('created_by', sa.BigInteger(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_by', sa.BigInteger(), nullable=False),
    sa.Column('is_deleted', sa.Boolean(), server_default=sa.text('0'), nullable=False),
    sa.Column('deleted_at', sa.DateTime(), nullable=True),
    sa.Column('deleted_by', sa.BigInteger(), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('code')
    )
    op.create_table('tab_sales_order_line',
    sa.Column('order_id', sa.BigInteger(), nullable=False),
    sa.Column('line_no', sa.Integer(), nullable=False),
    sa.Column('product_code', sa.String(length=50), nullable=False),
    sa.Column('product_name', sa.String(length=255), nullable=False),
    sa.Column('description', sa.String(length=500), nullable=False),
    sa.Column('spec', sa.String(length=255), nullable=False),
    sa.Column('unit', sa.String(length=25), nullable=False),
    sa.Column('warehouse_code', sa.String(length=50), nullable=False),
    sa.Column('qty', sa.Numeric(precision=18, scale=3), nullable=False),
    sa.Column('unit_price', sa.Numeric(precision=18, scale=4), nullable=False),
    sa.Column('discount_pct', sa.Numeric(precision=5, scale=2), nullable=False),
    sa.Column('discount_amount', sa.Numeric(precision=18, scale=2), nullable=False),
    sa.Column('vat_pct', sa.Numeric(precision=5, scale=2), nullable=False),
    sa.Column('vat_amount', sa.Numeric(precision=18, scale=2), nullable=False),
    sa.Column('amount', sa.Numeric(precision=18, scale=2), nullable=False),
    sa.Column('qty_produced', sa.Numeric(precision=18, scale=3), nullable=False),
    sa.Column('qty_stocked', sa.Numeric(precision=18, scale=3), nullable=False),
    sa.Column('qty_delivered', sa.Numeric(precision=18, scale=3), nullable=False),
    sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('created_by', sa.BigInteger(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_by', sa.BigInteger(), nullable=False),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_table('tab_supplier_production_profile',
    sa.Column('supplier_id', sa.BigInteger(), nullable=False),
    sa.Column('lead_days_own_materials', sa.Integer(), nullable=False),
    sa.Column('lead_days_supplier_btp', sa.Integer(), nullable=False),
    sa.Column('lead_days_all_supplier', sa.Integer(), nullable=False),
    sa.Column('tolerance_pct', sa.Numeric(precision=5, scale=2), nullable=False),
    sa.Column('require_materials_before_send', sa.Boolean(), nullable=False),
    sa.Column('qc_before_stock', sa.Boolean(), nullable=False),
    sa.Column('warehouse_code', sa.String(length=50), nullable=False),
    sa.Column('holidays', sa.JSON(), nullable=False),
    sa.Column('notice_days', sa.Integer(), nullable=False),
    sa.Column('working_hours', sa.String(length=100), nullable=False),
    sa.Column('note', sa.String(length=500), nullable=False),
    sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('created_by', sa.BigInteger(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_by', sa.BigInteger(), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('supplier_id')
    )
    op.create_index(op.f('ix_tab_customer_company_id'), 'tab_customer', ['company_id'], unique=False)
    op.create_index(op.f('ix_tab_customer_department_id'), 'tab_customer', ['department_id'], unique=False)
    op.create_index(op.f('ix_tab_customer_is_deleted'), 'tab_customer', ['is_deleted'], unique=False)
    op.create_index(op.f('ix_tab_customer_name'), 'tab_customer', ['name'], unique=False)
    op.create_index(op.f('ix_tab_customer_owner_user_id'), 'tab_customer', ['owner_user_id'], unique=False)
    op.create_index(op.f('ix_tab_customer_phone'), 'tab_customer', ['phone'], unique=False)
    op.create_index(op.f('ix_tab_customer_tax_code'), 'tab_customer', ['tax_code'], unique=False)
    op.create_index(op.f('ix_tab_customer_address_customer_id'), 'tab_customer_address', ['customer_id'], unique=False)
    op.create_index(op.f('ix_tab_customer_contact_customer_id'), 'tab_customer_contact', ['customer_id'], unique=False)
    op.create_index(op.f('ix_tab_outsource_order_company_id'), 'tab_outsource_order', ['company_id'], unique=False)
    op.create_index(op.f('ix_tab_outsource_order_is_deleted'), 'tab_outsource_order', ['is_deleted'], unique=False)
    op.create_index(op.f('ix_tab_outsource_order_product_code'), 'tab_outsource_order', ['product_code'], unique=False)
    op.create_index(op.f('ix_tab_outsource_order_production_order_id'), 'tab_outsource_order', ['production_order_id'], unique=False)
    op.create_index(op.f('ix_tab_outsource_order_status'), 'tab_outsource_order', ['status'], unique=False)
    op.create_index(op.f('ix_tab_outsource_order_supplier_id'), 'tab_outsource_order', ['supplier_id'], unique=False)
    op.create_index(op.f('ix_tab_outsource_order_material_material_code'), 'tab_outsource_order_material', ['material_code'], unique=False)
    op.create_index(op.f('ix_tab_outsource_order_material_order_id'), 'tab_outsource_order_material', ['order_id'], unique=False)
    op.create_index(op.f('ix_tab_outsource_receipt_order_id'), 'tab_outsource_receipt', ['order_id'], unique=False)
    op.create_index(op.f('ix_tab_production_material_request_material_code'), 'tab_production_material_request', ['material_code'], unique=False)
    op.create_index(op.f('ix_tab_production_material_request_order_id'), 'tab_production_material_request', ['order_id'], unique=False)
    op.create_index(op.f('ix_tab_production_material_request_pr_id'), 'tab_production_material_request', ['pr_id'], unique=False)
    op.create_index(op.f('ix_tab_production_order_company_id'), 'tab_production_order', ['company_id'], unique=False)
    op.create_index(op.f('ix_tab_production_order_confirm_status'), 'tab_production_order', ['confirm_status'], unique=False)
    op.create_index(op.f('ix_tab_production_order_department_id'), 'tab_production_order', ['department_id'], unique=False)
    op.create_index(op.f('ix_tab_production_order_is_deleted'), 'tab_production_order', ['is_deleted'], unique=False)
    op.create_index(op.f('ix_tab_production_order_production_status'), 'tab_production_order', ['production_status'], unique=False)
    op.create_index(op.f('ix_tab_production_order_sales_order_id'), 'tab_production_order', ['sales_order_id'], unique=False)
    op.create_index(op.f('ix_tab_production_order_supplier_id'), 'tab_production_order', ['supplier_id'], unique=False)
    op.create_index(op.f('ix_tab_production_order_check_order_id'), 'tab_production_order_check', ['order_id'], unique=False)
    op.create_index(op.f('ix_tab_production_order_line_order_id'), 'tab_production_order_line', ['order_id'], unique=False)
    op.create_index(op.f('ix_tab_production_order_line_product_code'), 'tab_production_order_line', ['product_code'], unique=False)
    op.create_index(op.f('ix_tab_qc_inspection_request_id'), 'tab_qc_inspection', ['request_id'], unique=False)
    op.create_index(op.f('ix_tab_qc_request_company_id'), 'tab_qc_request', ['company_id'], unique=False)
    op.create_index(op.f('ix_tab_qc_request_is_deleted'), 'tab_qc_request', ['is_deleted'], unique=False)
    op.create_index(op.f('ix_tab_qc_request_outsource_order_id'), 'tab_qc_request', ['outsource_order_id'], unique=False)
    op.create_index(op.f('ix_tab_qc_request_receipt_id'), 'tab_qc_request', ['receipt_id'], unique=False)
    op.create_index(op.f('ix_tab_qc_request_status'), 'tab_qc_request', ['status'], unique=False)
    op.create_index(op.f('ix_tab_sales_order_approver_user_id'), 'tab_sales_order', ['approver_user_id'], unique=False)
    op.create_index(op.f('ix_tab_sales_order_company_id'), 'tab_sales_order', ['company_id'], unique=False)
    op.create_index(op.f('ix_tab_sales_order_customer_id'), 'tab_sales_order', ['customer_id'], unique=False)
    op.create_index(op.f('ix_tab_sales_order_department_id'), 'tab_sales_order', ['department_id'], unique=False)
    op.create_index(op.f('ix_tab_sales_order_is_deleted'), 'tab_sales_order', ['is_deleted'], unique=False)
    op.create_index(op.f('ix_tab_sales_order_owner_user_id'), 'tab_sales_order', ['owner_user_id'], unique=False)
    op.create_index(op.f('ix_tab_sales_order_production_request_status'), 'tab_sales_order', ['production_request_status'], unique=False)
    op.create_index(op.f('ix_tab_sales_order_status'), 'tab_sales_order', ['status'], unique=False)
    op.create_index(op.f('ix_tab_sales_order_line_order_id'), 'tab_sales_order_line', ['order_id'], unique=False)
    op.create_index(op.f('ix_tab_sales_order_line_product_code'), 'tab_sales_order_line', ['product_code'], unique=False)
    op.add_column('tab_stock_doc', sa.Column('origin_type', sa.String(length=30), server_default='', nullable=False))
    op.add_column('tab_stock_doc', sa.Column('origin_id', sa.BigInteger(), server_default='0', nullable=False))
    op.create_index(op.f('ix_tab_stock_doc_origin_id'), 'tab_stock_doc', ['origin_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_tab_stock_doc_origin_id"), table_name="tab_stock_doc")
    op.drop_column("tab_stock_doc", "origin_id")
    op.drop_column("tab_stock_doc", "origin_type")
    op.drop_table("tab_supplier_production_profile")
    op.drop_table("tab_sales_order_line")
    op.drop_table("tab_sales_order")
    op.drop_table("tab_sales_approval_limit")
    op.drop_table("tab_qc_request")
    op.drop_table("tab_qc_inspection")
    op.drop_table("tab_production_order_line")
    op.drop_table("tab_production_order_check")
    op.drop_table("tab_production_order")
    op.drop_table("tab_production_material_request")
    op.drop_table("tab_outsource_receipt")
    op.drop_table("tab_outsource_order_material")
    op.drop_table("tab_outsource_order")
    op.drop_table("tab_customer_contact")
    op.drop_table("tab_customer_address")
    op.drop_table("tab_customer")
