"""duoc-CR-876 Sản xuất: bảng `tab_bom_fee`, phí gia công của từng bản định mức (tiền cho 1 đơn vị đầu ra, chưa VAT).

`fee_role` dùng ba vai phí của `BomLineRole` (11 phí phối, 12 phí đóng gói, 13 chi phí khác). Viết tay, chạy lại được: bảng đã có thì
bỏ qua.

Revision ID: bomfee876
Revises: stock828
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "bomfee876"
down_revision: Union[str, None] = "stock828"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _has_table() -> bool:
    return "tab_bom_fee" in sa.inspect(op.get_bind()).get_table_names()


def upgrade() -> None:
    if _has_table():
        return
    op.create_table(
        "tab_bom_fee",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("bom_id", sa.BigInteger(), sa.ForeignKey("tab_bom.id", ondelete="CASCADE"), nullable=False),
        sa.Column("fee_role", sa.SmallInteger(), nullable=False),
        sa.Column("amount", sa.Numeric(18, 2), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("created_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.UniqueConstraint("bom_id", "fee_role", name="uq_tab_bom_fee_role"),
    )


def downgrade() -> None:
    if _has_table():
        op.drop_table("tab_bom_fee")
