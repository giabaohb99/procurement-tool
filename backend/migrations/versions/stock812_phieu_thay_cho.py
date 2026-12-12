"""bao-CR-810 Kho: phiếu kho ghi *thay cho phiếu đã hủy nào* (cột replaces_doc_id).

Viết tay, không import `app`. Chạy lại được: cột đã có thì bỏ qua.

Revision ID: stock812
Revises: sanpham811
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "stock812"
down_revision: Union[str, None] = "sanpham811"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_TABLE = "tab_stock_doc"
_COLUMN = "replaces_doc_id"
_FK = "fk_tab_stock_doc_replaces_doc_id"
_INDEX = "ix_tab_stock_doc_replaces_doc_id"


def _has_column() -> bool:
    return any(c["name"] == _COLUMN for c in sa.inspect(op.get_bind()).get_columns(_TABLE))


def upgrade() -> None:
    if _has_column():
        return
    op.add_column(_TABLE, sa.Column(_COLUMN, sa.BigInteger(), nullable=True))
    op.create_index(_INDEX, _TABLE, [_COLUMN])
    op.create_foreign_key(_FK, _TABLE, _TABLE, [_COLUMN], ["id"], ondelete="RESTRICT")


def downgrade() -> None:
    if not _has_column():
        return
    op.drop_constraint(_FK, _TABLE, type_="foreignkey")
    op.drop_index(_INDEX, table_name=_TABLE)
    op.drop_column(_TABLE, _COLUMN)
