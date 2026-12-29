"""Loại yêu cầu của dòng Yêu cầu sản xuất thành mã số (plan điều 59): 1 Mới, 2 Xử lý.

Revision ID: sxdh839
Revises: stock830
Create Date: 2026-12-29

Cột `tab_production_request_line.request_kind` trước là ô chữ gõ tay. Dữ liệu cũ: chữ *Xử lý* (bỏ khoảng trắng hai đầu, không
phân biệt hoa thường) thành 2, còn lại (kể cả rỗng, *Mới*) thành 1. Hạ thì đổi ngược 2 thành *Xử lý*, còn lại *Mới*.
Chạy lại được: cột đã là số thì lên bỏ qua, đã là chữ thì hạ bỏ qua.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "sxdh839"
down_revision: Union[str, None] = "stock830"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TABLE = "tab_production_request_line"
COLUMN = "request_kind"


def _is_text() -> bool:
    col = next(c for c in sa.inspect(op.get_bind()).get_columns(TABLE) if c["name"] == COLUMN)
    return isinstance(col["type"], sa.String)


def upgrade() -> None:
    if not _is_text():
        return
    op.execute(f"UPDATE {TABLE} SET {COLUMN} = CASE WHEN LOWER(TRIM({COLUMN})) = 'xử lý' THEN '2' ELSE '1' END")
    op.alter_column(TABLE, COLUMN, existing_type=sa.String(50), type_=sa.SmallInteger(), nullable=False,
                    server_default="1")


def downgrade() -> None:
    if _is_text():
        return
    op.alter_column(TABLE, COLUMN, existing_type=sa.SmallInteger(), type_=sa.String(50), nullable=False,
                    server_default="")
    op.execute(f"UPDATE {TABLE} SET {COLUMN} = CASE WHEN {COLUMN} = '2' THEN 'Xử lý' ELSE 'Mới' END")
