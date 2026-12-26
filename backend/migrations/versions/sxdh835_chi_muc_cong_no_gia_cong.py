"""Công nợ nơi gia công: chỉ mục ghép cho câu tìm khoản phải trả theo nguồn (plan điều 25, 49; thiết kế dữ liệu mục 14).

Revision ID: sxdh835
Revises: sxdh834
Create Date: 2026-12-26

`payable.upsert` tìm khoản theo (`source_type`, `ref_type`, `ref_id`); nguồn `production` sinh một khoản mỗi lần nhập nên bảng
lớn nhanh. Không thêm cột: thuế suất lấy theo cột `vat` có sẵn của nơi gia công (điều 49). Chạy lại được.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "sxdh835"
down_revision: Union[str, None] = "sxdh834"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

NAME = "ix_tab_payable_source_ref"
TABLE = "tab_payable"


def _has() -> bool:
    return NAME in {i["name"] for i in sa.inspect(op.get_bind()).get_indexes(TABLE)}


def upgrade() -> None:
    if not _has():
        op.create_index(NAME, TABLE, ["source_type", "ref_type", "ref_id"])


def downgrade() -> None:
    if _has():
        op.drop_index(NAME, table_name=TABLE)
