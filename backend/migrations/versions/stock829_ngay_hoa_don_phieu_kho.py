"""bao-CR-810 phiếu kho: cột `invoice_date` (Ngày hóa đơn) ở `tab_stock_doc`, sửa được sau khi xác nhận như Số hóa đơn.

Đối chiếu vòng 2 mục B5: ghi Nhập mua ngay, hóa đơn về thì điền số và ngày, ngày phiếu không đổi. Cho phép null: phiếu cũ và
phiếu chưa có hóa đơn để trống. Chạy lại được: đã có cột thì bỏ qua.

Revision ID: stock829
Revises: asoffer810
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "stock829"
down_revision: Union[str, None] = "asoffer810"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TABLE = "tab_stock_doc"


def upgrade() -> None:
    if "invoice_date" not in {c["name"] for c in sa.inspect(op.get_bind()).get_columns(TABLE)}:
        op.add_column(TABLE, sa.Column("invoice_date", sa.Date(), nullable=True))


def downgrade() -> None:
    if "invoice_date" in {c["name"] for c in sa.inspect(op.get_bind()).get_columns(TABLE)}:
        op.drop_column(TABLE, "invoice_date")
