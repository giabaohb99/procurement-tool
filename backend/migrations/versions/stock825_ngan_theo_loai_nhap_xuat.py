"""bao-CR-810 Kho: loại nhập xuất quyết định ngăn đi, ngăn đến (cột from_sub_kind, to_sub_kind của tab_stock_reason).

Phiếu xuất, chuyển, điều chỉnh chọn kho vật lý; máy suy ngăn (kho con) theo loại nhập xuất. Thiết kế:
`doc/erp/kho/plans/261219-o-chon-kho-theo-kho-vat-ly/plan.md` mục 5 và 6.

`ensure_stock_reasons` chỉ chèn loại mới, không cập nhật loại đã có, nên chính migration này điền hai cột cho các loại có sẵn
theo bảng mục 5, CHỈ khi cột đang trống (quản trị đã sửa thì giữ). Bảng dưới chép tay từ `reason_seed.REASON_SUB_KINDS`
(migration không import `app`). Số là `SubWarehouseKind`: 1 Dùng được, 2 Chờ kiểm, 3 Lỗi, 5 Chờ hủy.

Viết tay, chạy lại được: thiếu cột nào thêm cột đó.

Revision ID: stock825
Revises: stock824
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "stock825"
down_revision: Union[str, None] = "stock824"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_TABLE = "tab_stock_reason"
_COLUMNS = ("from_sub_kind", "to_sub_kind")

_USABLE, _PENDING_QC, _DEFECT, _SCRAP = 1, 2, 3, 5
#  mã loại: (ngăn đi, ngăn đến); None = để trống.
_SUB_KINDS = {
    "XUAT_SX": (_USABLE, None),
    "XUAT_TANG": (_USABLE, None),
    "XUAT_MAU": (_USABLE, None),
    "XUAT_CP": (_USABLE, None),
    "XUAT_BAN_NB": (_USABLE, None),
    "XUAT_BAN_GC": (_USABLE, None),
    "XUAT_PHOI": (_USABLE, None),
    "XUAT_XL_LOI": (_DEFECT, None),
    "XUAT_HUY": (_SCRAP, None),
    "KIEM_DAT": (_PENDING_QC, _USABLE),
    "PHAT_HIEN_LOI": (_USABLE, _DEFECT),
    "XU_LY_XONG": (_DEFECT, _USABLE),
    "CHUYEN_HUY": (None, _SCRAP),
}


def _columns() -> set[str]:
    return {c["name"] for c in sa.inspect(op.get_bind()).get_columns(_TABLE)}


def upgrade() -> None:
    have = _columns()
    for column in _COLUMNS:
        if column not in have:
            op.add_column(_TABLE, sa.Column(column, sa.SmallInteger(), nullable=True))
    for code, kinds in _SUB_KINDS.items():
        for column, value in zip(_COLUMNS, kinds):
            if value is None:
                continue
            op.execute(sa.text(f"UPDATE {_TABLE} SET {column} = :value WHERE code = :code AND {column} IS NULL")
                       .bindparams(value=value, code=code))


def downgrade() -> None:
    have = _columns()
    for column in _COLUMNS:
        if column in have:
            op.drop_column(_TABLE, column)
