"""bao-CR-810 Kho: nhóm phiếu nhập tách theo kho con (cột group_doc_id).

Phiếu nhập lập ở kho vật lý, lúc xác nhận máy tách thành nhiều phiếu theo kho con; phiếu tách ra trỏ về phiếu gốc ở cột này
(trống = không thuộc nhóm). Thiết kế: `doc/erp/kho/plans/261216-nhap-tu-xep-kho-con-va-bao-cao/plan.md` mục 2.3.

Viết tay, không import `app`. Chạy lại được và bù từng phần: cột, chỉ mục, khóa ngoài, thiếu phần nào thì thêm phần đó.

Revision ID: stock824
Revises: gopsp823
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "stock824"
down_revision: Union[str, None] = "gopsp823"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_TABLE = "tab_stock_doc"
_COLUMN = "group_doc_id"
_FK = "fk_tab_stock_doc_group_doc_id"
_INDEX = "ix_tab_stock_doc_group_doc_id"


def _inspector():
    return sa.inspect(op.get_bind())


def _has_column() -> bool:
    return any(c["name"] == _COLUMN for c in _inspector().get_columns(_TABLE))


def _has_index() -> bool:
    #  MySQL tự dựng chỉ mục cho khóa ngoài khi chưa có: chỉ mục nào phủ đúng cột cũng tính là có.
    return any(ix.get("column_names") == [_COLUMN] for ix in _inspector().get_indexes(_TABLE))


def _index_names() -> set[str]:
    return {ix["name"] for ix in _inspector().get_indexes(_TABLE)}


def _has_fk() -> bool:
    return any(fk.get("constrained_columns") == [_COLUMN] for fk in _inspector().get_foreign_keys(_TABLE))


def upgrade() -> None:
    if not _has_column():
        op.add_column(_TABLE, sa.Column(_COLUMN, sa.BigInteger(), nullable=True))
    if not _has_index():
        op.create_index(_INDEX, _TABLE, [_COLUMN])
    if not _has_fk():
        op.create_foreign_key(_FK, _TABLE, _TABLE, [_COLUMN], ["id"], ondelete="RESTRICT")


def downgrade() -> None:
    if not _has_column():
        return
    for fk in _inspector().get_foreign_keys(_TABLE):
        if fk.get("constrained_columns") == [_COLUMN] and fk.get("name"):
            op.drop_constraint(fk["name"], _TABLE, type_="foreignkey")
    if _INDEX in _index_names():
        op.drop_index(_INDEX, table_name=_TABLE)
    op.drop_column(_TABLE, _COLUMN)
