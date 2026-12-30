"""duoc-CR-938: vai trò Nhân sự thôi mở sẵn hai tab lịch sử của trang sản phẩm.

Revision ID: lichsusp938
Revises: noidungdm933
Create Date: 2026-12-30

`quyentab927` chép quyền xem sản phẩm sang mọi tab nên ai cũng thấy *Lịch sử mua hàng*, *Lịch sử thay đổi*. Anh Được chốt 30/12/2026: được
tick quyền mới xem. Chỉ gỡ ở vai trò nền `employee`; vai trò khác giữ nguyên, ai cần thì tick ở màn Phân quyền.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "lichsusp938"
down_revision: Union[str, None] = "noidungdm933"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

ENTITIES = ("product_purchase_history", "product_history")
ROLE = sa.table("tab_role", sa.column("id", sa.BigInteger), sa.column("code", sa.String))
PERMISSION = sa.table("tab_permission", sa.column("role_id", sa.BigInteger), sa.column("entity", sa.String), sa.column("scope", sa.String),
                      sa.column("created_by", sa.BigInteger), sa.column("updated_by", sa.BigInteger),
                      *(sa.column(f"can_{a}", sa.Boolean) for a in ("read", "create", "write", "delete", "approve", "cancel", "print", "export", "import")))


def _find_role_id(bind) -> int | None:
    return bind.scalar(sa.select(ROLE.c.id).where(ROLE.c.code == "employee"))


def upgrade() -> None:
    bind = op.get_bind()
    role_id = _find_role_id(bind)
    if role_id is not None:
        bind.execute(PERMISSION.delete().where(PERMISSION.c.role_id == role_id, PERMISSION.c.entity.in_(ENTITIES)))


def downgrade() -> None:
    bind = op.get_bind()
    role_id = _find_role_id(bind)
    if role_id is None:
        return
    held = set(bind.scalars(sa.select(PERMISSION.c.entity).where(PERMISSION.c.role_id == role_id)))
    rows = [{"role_id": role_id, "entity": e, "scope": "all", "created_by": 0, "updated_by": 0, "can_read": True,
             **{f"can_{a}": False for a in ("create", "write", "delete", "approve", "cancel", "print", "export", "import")}}
            for e in ENTITIES if e not in held]
    if rows:
        op.bulk_insert(PERMISSION, rows)
