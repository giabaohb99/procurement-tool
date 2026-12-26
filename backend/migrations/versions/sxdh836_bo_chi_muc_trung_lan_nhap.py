"""Bỏ chỉ mục thừa của lần nhập (rà nhiều người cùng lúc của Agent 4, điểm nhỏ 3).

Revision ID: sxdh836
Revises: sxdh835
Create Date: 2026-12-26

`ix_tab_production_receipt_line` (`order_line_id`, `receipt_no`) trùng đúng hai cột với khóa duy nhất
`uq_tab_production_receipt_line_no` (sxdh833), nên mỗi lần ghi phải cập nhật hai chỉ mục như nhau. Khóa duy nhất vẫn phục vụ
câu tìm theo dòng và khóa ngoài theo `order_line_id`. Chạy lại được; chỉ bỏ khi khóa duy nhất đã có.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "sxdh836"
down_revision: Union[str, None] = "sxdh835"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

NAME = "ix_tab_production_receipt_line"
UNIQUE = "uq_tab_production_receipt_line_no"
TABLE = "tab_production_receipt"


def _indexes() -> set[str]:
    insp = sa.inspect(op.get_bind())
    names = {i["name"] for i in insp.get_indexes(TABLE)}
    return names | {u["name"] for u in insp.get_unique_constraints(TABLE)}


def upgrade() -> None:
    names = _indexes()
    if NAME in names and UNIQUE in names:
        op.drop_index(NAME, table_name=TABLE)


def downgrade() -> None:
    if NAME not in _indexes():
        op.create_index(NAME, TABLE, ["order_line_id", "receipt_no"])
