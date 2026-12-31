"""duoc-CR-944: giới hạn loại hàng ghi ngay trên vai trò.

Revision ID: vaithanhpham944
Revises: noigiacong939
Create Date: 2026-12-31

Thêm `tab_role.item_role_limit` (số `ItemRole`, cách nhau dấu phẩy; rỗng là mọi loại). Vai trò đang có đều để rỗng nên không ai đổi quyền; vai
*Sản phẩm — Xem thông tin thành phẩm* do `seed_standard_roles` tạo lúc khởi động. Chạy lại được.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "vaithanhpham944"
down_revision: Union[str, None] = "noigiacong939"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TABLE = "tab_role"
COLUMN = "item_role_limit"


def _has() -> bool:
    return COLUMN in {c["name"] for c in sa.inspect(op.get_bind()).get_columns(TABLE)}


def upgrade() -> None:
    if not _has():
        op.add_column(TABLE, sa.Column(COLUMN, sa.String(50), nullable=False, server_default=""))


def downgrade() -> None:
    #  Mất cột là vai có giới hạn thành xem MỌI loại hàng, nên gỡ quyền của các vai đó trước.
    if _has():
        op.get_bind().execute(sa.text(f"DELETE FROM tab_permission WHERE role_id IN (SELECT id FROM {TABLE} WHERE {COLUMN} <> '')"))
        op.drop_column(TABLE, COLUMN)
