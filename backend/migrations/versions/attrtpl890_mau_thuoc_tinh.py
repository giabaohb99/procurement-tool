"""duoc-CR-890 Sản xuất: bảng `tab_attribute_template` (mẫu thuộc tính điền sẵn khi thêm sản phẩm). Bảng rỗng, chạy lại được.

Revision ID: attrtpl890
Revises: barcode889
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "attrtpl890"
down_revision: Union[str, None] = "barcode889"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TABLE = "tab_attribute_template"


def _has_table() -> bool:
    return sa.inspect(op.get_bind()).has_table(TABLE)


def upgrade() -> None:
    if _has_table():
        return
    op.create_table(
        TABLE,
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("name_key", sa.String(100), nullable=False),
        sa.Column("item_role", sa.SmallInteger(), nullable=False, server_default="0"),
        sa.Column("item_group_id", sa.BigInteger(), nullable=True),
        sa.Column("items", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("created_by", sa.BigInteger(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_by", sa.BigInteger(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name_key", name="uq_tab_attribute_template_name_key"),
        sa.ForeignKeyConstraint(["item_group_id"], ["tab_item_group.id"], ondelete="SET NULL"),
    )
    op.create_index("ix_tab_attribute_template_group", TABLE, ["item_group_id"])


def downgrade() -> None:
    if _has_table():
        op.drop_table(TABLE)
