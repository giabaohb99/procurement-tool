"""duoc-CR-880 Sản xuất: gỡ giá thành khỏi định mức. Bỏ bảng `tab_bom_fee` (duoc-CR-876) và các dòng quyền của khóa `bom_cost`.

Không sửa bản `bomfee876` vì bản đó đã đẩy lên nhánh chung. Chạy lại được. Lùi thì dựng lại bảng trống; quyền đã tick không khôi phục.

Revision ID: bomfee880
Revises: bomfee876
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "bomfee880"
down_revision: Union[str, None] = "bomfee876"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _has_table() -> bool:
    return "tab_bom_fee" in sa.inspect(op.get_bind()).get_table_names()


def upgrade() -> None:
    for table in ("tab_permission", "tab_user_scope"):
        op.execute(sa.text(f"DELETE FROM {table} WHERE entity = 'bom_cost'"))
    if _has_table():
        op.drop_table("tab_bom_fee")


def downgrade() -> None:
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
