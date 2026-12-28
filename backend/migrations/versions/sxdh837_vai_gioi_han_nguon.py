"""Cờ giới hạn nguồn trên vai (plan Sản xuất điều 55, 28/12).

Revision ID: sxdh837
Revises: sxdh836
Create Date: 2026-12-28

Thêm `tab_role.source_limit` (nguồn công nợ / yêu cầu thanh toán vai được thấy, cách nhau dấu phẩy; rỗng là không giới hạn) và
ghi `production` cho hai vai mẫu `mfg_coordinator`, `mfg_manager` (trước đây khóa theo mã vai trong mã nguồn). Chỉ ghi khi ô còn
rỗng, không đụng vai khác nên quyền của các vai cũ không đổi. Chạy lại được.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "sxdh837"
down_revision: Union[str, None] = "sxdh836"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TABLE = "tab_role"
COLUMN = "source_limit"
LIMITED_ROLES = ("mfg_coordinator", "mfg_manager")


def _has() -> bool:
    return COLUMN in {c["name"] for c in sa.inspect(op.get_bind()).get_columns(TABLE)}


def upgrade() -> None:
    if not _has():
        op.add_column(TABLE, sa.Column(COLUMN, sa.String(100), nullable=False, server_default=""))
    op.get_bind().execute(sa.text(f"UPDATE {TABLE} SET {COLUMN} = 'production' "
                                  f"WHERE code IN :codes AND ({COLUMN} IS NULL OR {COLUMN} = '')")
                          .bindparams(sa.bindparam("codes", expanding=True)), {"codes": list(LIMITED_ROLES)})


def downgrade() -> None:
    if _has():
        op.drop_column(TABLE, COLUMN)
