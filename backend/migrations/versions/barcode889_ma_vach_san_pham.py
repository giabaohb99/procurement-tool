"""duoc-CR-889 Sản xuất: cột `barcode` (mã vạch in sẵn trên hàng) ở `tab_product`, duy nhất, NULL là chưa có. Chạy lại được.

Revision ID: barcode889
Revises: grpreq888
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "barcode889"
down_revision: Union[str, None] = "grpreq888"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TABLE, COLUMN = "tab_product", "barcode"


def _has_column() -> bool:
    return COLUMN in {c["name"] for c in sa.inspect(op.get_bind()).get_columns(TABLE)}


def _index_names() -> set[str]:
    return {i["name"] for i in sa.inspect(op.get_bind()).get_indexes(TABLE)}


def upgrade() -> None:
    if not _has_column():
        op.add_column(TABLE, sa.Column(COLUMN, sa.String(50), nullable=True))
    if COLUMN not in _index_names():
        op.create_index(COLUMN, TABLE, [COLUMN], unique=True)


def downgrade() -> None:
    if COLUMN in _index_names():
        op.drop_index(COLUMN, table_name=TABLE)
    if _has_column():
        op.drop_column(TABLE, COLUMN)
