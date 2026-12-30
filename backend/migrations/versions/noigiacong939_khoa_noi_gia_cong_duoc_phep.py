"""duoc-CR-939: khóa quyền riêng cho Nơi gia công được phép.

Revision ID: noigiacong939
Revises: lichsusp938
Create Date: 2026-12-30

Trước đây trang này mở theo `bom.read` hoặc `legal_name.read`, nên vai trò nào đang có một trong hai thì nhận `allowed_processor.read`, không ai mất
quyền. Trừ vai *Sản phẩm — Xem thông tin chung* (duoc-CR-938): anh Được chốt người thiết kế không xem nơi gia công. Chạy lại được.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "noigiacong939"
down_revision: Union[str, None] = "lichsusp938"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

ENTITY = "allowed_processor"
SOURCES = ("bom", "legal_name")
EXCLUDED_ROLE = "product_info_viewer"
OTHER_ACTIONS = ("create", "write", "delete", "approve", "cancel", "print", "export", "import")
ROLE = sa.table("tab_role", sa.column("id", sa.BigInteger), sa.column("code", sa.String))
PERMISSION = sa.table("tab_permission", sa.column("role_id", sa.BigInteger), sa.column("entity", sa.String), sa.column("scope", sa.String),
                      sa.column("created_by", sa.BigInteger), sa.column("updated_by", sa.BigInteger), sa.column("can_read", sa.Boolean),
                      *(sa.column(f"can_{a}", sa.Boolean) for a in OTHER_ACTIONS))


def upgrade() -> None:
    bind = op.get_bind()
    readers = set(bind.scalars(sa.select(PERMISSION.c.role_id).where(PERMISSION.c.entity.in_(SOURCES), PERMISSION.c.can_read.is_(True))))
    held = set(bind.scalars(sa.select(PERMISSION.c.role_id).where(PERMISSION.c.entity == ENTITY)))
    excluded = set(bind.scalars(sa.select(ROLE.c.id).where(ROLE.c.code == EXCLUDED_ROLE)))
    rows = [{"role_id": r, "entity": ENTITY, "scope": "all", "created_by": 0, "updated_by": 0, "can_read": True,
             **{f"can_{a}": False for a in OTHER_ACTIONS}} for r in sorted(readers - held - excluded)]
    if rows:
        op.bulk_insert(PERMISSION, rows)


def downgrade() -> None:
    op.execute(PERMISSION.delete().where(PERMISSION.c.entity == ENTITY))
