"""Chỉ mục (company_id, send_delay_days) cho ô lọc cảnh báo của danh sách đơn sản xuất (H02).

Revision ID: sxdh838
Revises: sxdh837
Create Date: 2026-12-28

Ô lọc *trễ / sắp trễ* viết thành hai nhánh UNION ALL (order_query._warning_ids_filter). Nhánh *đã gửi* lọc
`company_id = ? AND send_delay_days > 5`; chỉ mục một cột `send_delay_days` không thu hẹp theo công ty nên MySQL quét cả bảng
(EXPLAIN của Agent 3: 98.922 dòng). Chạy lại được.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "sxdh838"
down_revision: Union[str, None] = "sxdh837"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

NAME = "ix_tab_production_order_company_delay"
TABLE = "tab_production_order"


def _has() -> bool:
    return NAME in {i["name"] for i in sa.inspect(op.get_bind()).get_indexes(TABLE)}


def upgrade() -> None:
    if not _has():
        op.create_index(NAME, TABLE, ["company_id", "send_delay_days"])


def downgrade() -> None:
    if _has():
        op.drop_index(NAME, table_name=TABLE)
