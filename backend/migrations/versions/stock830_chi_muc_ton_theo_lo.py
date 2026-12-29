"""Chỉ mục phủ (lot_id, warehouse_id, owner_type, company_id, qty) cho màn Lô hàng (plan 261229-man-lo-hang-dot-1 mục 8 điểm 6).

Revision ID: stock830
Revises: sxdh838
Create Date: 2026-12-29

Danh sách lô cộng tồn theo lô (chỉ ngăn được tính: kho trong tập đếm và hàng của mình) trên mọi dòng tồn có lô. Chỉ mục một cột
`lot_id` bắt MySQL đọc lại từng dòng; chỉ mục phủ đủ cột thì cộng ngay trên chỉ mục (đo 50.000 lô, 75.000 dòng tồn: một câu
cộng 139 ms còn 99 ms). Khi tạo chỉ mục này MySQL có thể bỏ chỉ mục khóa ngoại `lot_id` tự sinh, nên lúc hạ phải dựng lại một
chỉ mục `lot_id` trước khi xóa. Chạy lại được.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "stock830"
down_revision: Union[str, None] = "sxdh838"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

NAME = "ix_tab_stock_balance_lot_cover"
FK_NAME = "ix_tab_stock_balance_lot_id"
TABLE = "tab_stock_balance"


def _names() -> set[str]:
    return {i["name"] for i in sa.inspect(op.get_bind()).get_indexes(TABLE)}


def upgrade() -> None:
    if NAME not in _names():
        op.create_index(NAME, TABLE, ["lot_id", "warehouse_id", "owner_type", "company_id", "qty"])


def downgrade() -> None:
    names = _names()
    if NAME not in names:
        return
    if not any(i["column_names"][:1] == ["lot_id"] and i["name"] != NAME
               for i in sa.inspect(op.get_bind()).get_indexes(TABLE)):
        op.create_index(FK_NAME, TABLE, ["lot_id"])
    op.drop_index(NAME, table_name=TABLE)
