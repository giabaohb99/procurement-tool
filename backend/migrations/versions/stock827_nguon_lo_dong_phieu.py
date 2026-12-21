"""bao-CR-810 Kho: cột *nguồn lô* của dòng phiếu kho (lot_source của tab_stock_doc_line).

0 chưa chọn, 1 người chọn, 2 máy chọn lô hạn gần nhất (`LotSource`, thiết kế `08-lo-han-dung-so-seri.md` mục 4.1, luật tạm
chủ dự án chọn 21/12/2026). Dòng cũ có lô coi là người chọn, dòng cũ không lô là chưa chọn. Viết tay, chạy lại được.

Revision ID: stock827
Revises: stock826
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "stock827"
down_revision: Union[str, None] = "stock826"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_TABLE = "tab_stock_doc_line"
_COLUMN = "lot_source"


def _columns() -> set[str]:
    return {c["name"] for c in sa.inspect(op.get_bind()).get_columns(_TABLE)}


def upgrade() -> None:
    if _COLUMN in _columns():
        return
    op.add_column(_TABLE, sa.Column(_COLUMN, sa.SmallInteger(), nullable=False, server_default="0"))
    op.execute(sa.text(f"UPDATE {_TABLE} SET {_COLUMN} = 1 WHERE lot_id IS NOT NULL"))


def downgrade() -> None:
    if _COLUMN in _columns():
        op.drop_column(_TABLE, _COLUMN)
