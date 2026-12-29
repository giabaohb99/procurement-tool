"""Nhớ trạng thái tự động lúc đặt tay của Đơn hàng sản xuất (plan Sản xuất điều 70).

Revision ID: sxdh842
Revises: sxdh841
Create Date: 2026-12-29

Thêm cột `tab_production_order.status_auto_at_manual` (SMALLINT, cho trống). Đơn đặt tay từ trước giữ trống: máy không biết
trạng thái tự động lúc đó nên không nhắc. Chạy lại được: cột đã có thì bỏ qua. Hạ thì bỏ cột.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "sxdh842"
down_revision: Union[str, None] = "sxdh841"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TABLE = "tab_production_order"
COLUMN = "status_auto_at_manual"


def _has() -> bool:
    return COLUMN in {c["name"] for c in sa.inspect(op.get_bind()).get_columns(TABLE)}


def upgrade() -> None:
    if not _has():
        op.add_column(TABLE, sa.Column(COLUMN, sa.SmallInteger(), nullable=True))


def downgrade() -> None:
    if _has():
        op.drop_column(TABLE, COLUMN)
