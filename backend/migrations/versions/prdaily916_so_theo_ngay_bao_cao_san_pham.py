"""duoc-CR-916: bảng số theo ngày của hai báo cáo sản phẩm, để vẽ đường *Số mã còn thiếu theo ngày*.

Chỉ thêm bảng mới. Chạy lại được.

Revision ID: prdaily916
Revises: legallic914
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "prdaily916"
down_revision: Union[str, None] = "legallic914"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TABLE = "tab_product_report_daily"


def _has_table() -> bool:
    return TABLE in sa.inspect(op.get_bind()).get_table_names()


def upgrade() -> None:
    if _has_table():
        return
    op.create_table(
        TABLE,
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("report", sa.SmallInteger(), nullable=False),
        sa.Column("item_role", sa.SmallInteger(), nullable=False),
        sa.Column("day", sa.Date(), nullable=False),
        sa.Column("scanned", sa.Integer(), nullable=False),
        sa.Column("affected", sa.Integer(), nullable=False),
        sa.Column("issue_counts", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("report", "item_role", "day", name="uq_product_report_daily"))


def downgrade() -> None:
    if _has_table():
        op.drop_table(TABLE)
