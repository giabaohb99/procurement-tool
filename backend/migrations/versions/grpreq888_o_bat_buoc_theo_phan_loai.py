"""duoc-CR-888 Sản xuất: ô thuộc tính bắt buộc theo từng phân loại. Thêm cột `is_required` vào `tab_item_group_attribute`.

Mặc định 0: chưa phân loại nào có ô bắt buộc, người quản lý tự bật. Chạy lại được.

Revision ID: grpreq888
Revises: bomfee880
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "grpreq888"
down_revision: Union[str, None] = "bomfee880"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TABLE, COLUMN = "tab_item_group_attribute", "is_required"


def _has_column() -> bool:
    return COLUMN in {c["name"] for c in sa.inspect(op.get_bind()).get_columns(TABLE)}


def upgrade() -> None:
    if not _has_column():
        op.add_column(TABLE, sa.Column(COLUMN, sa.Boolean(), nullable=False, server_default=sa.text("0")))


def downgrade() -> None:
    if _has_column():
        op.drop_column(TABLE, COLUMN)
