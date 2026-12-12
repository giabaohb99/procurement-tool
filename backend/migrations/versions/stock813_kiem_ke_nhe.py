"""bao-CR-810 Kho: kiểm kê bản nhẹ trên phiếu điều chỉnh (cột book_qty, counted_qty của dòng phiếu).

Viết tay, không import `app`. Chạy lại được: cột đã có thì bỏ qua.

Revision ID: stock813
Revises: stock812
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "stock813"
down_revision: Union[str, None] = "stock812"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_TABLE = "tab_stock_doc_line"
_COLUMNS = ("book_qty", "counted_qty")


def _existing() -> set[str]:
    return {c["name"] for c in sa.inspect(op.get_bind()).get_columns(_TABLE)}


def upgrade() -> None:
    have = _existing()
    for name in _COLUMNS:
        if name not in have:
            op.add_column(_TABLE, sa.Column(name, sa.Numeric(18, 3), nullable=True))


def downgrade() -> None:
    have = _existing()
    for name in reversed(_COLUMNS):
        if name in have:
            op.drop_column(_TABLE, name)
