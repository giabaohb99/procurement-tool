"""duoc-CR-927: mỗi tab của trang sản phẩm một khóa quyền.

Revision ID: quyentab927
Revises: giathanh920
Create Date: 2026-12-29

Chỉ thêm dòng ở `tab_permission`: vai trò nào đang làm được gì nhờ khóa cũ thì nhận khóa mới tương ứng, nên không ai mất quyền lúc
nâng cấp, trừ `bom_formula` (công thức, bí mật) không cấp cho hai vai Pháp lý và Xem định mức. Khóa nào vai trò đã có dòng thì bỏ qua, chạy lại được. Gỡ bớt (vd công thức bán thành phẩm) là việc ở màn Phân quyền.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "quyentab927"
down_revision: Union[str, None] = "giathanh920"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

ACTIONS = ("read", "create", "write", "delete", "approve", "cancel", "print", "export", "import")
#  Khóa mới -> ((khóa cũ, hành động được chép), ...). Bản cố định của `seed.PRODUCT_TAB_SOURCES` lúc viết migration.
SOURCES = {
    "bom_formula": (("bom", ("read",)),),
    "bom_where_used": (("bom", ("read",)),),
    "product_purchase_history": (("product", ("read",)),),
    "product_history": (("product", ("read",)),),
    "product_supplier_code": (("bom", ("read", "export")), ("supplier", ("read", "export")), ("product", ("write", "approve"))),
    "product_file": (("product", ("read", "create", "write")),),
}
#  Bản cố định của `seed.ROLES_WITHOUT_FORMULA`.
ROLES_WITHOUT_FORMULA = ("mfg_legal", "mfg_bom_viewer")
ROLE = sa.table("tab_role", sa.column("id", sa.BigInteger), sa.column("code", sa.String))
PERMISSION = sa.table("tab_permission", sa.column("role_id", sa.BigInteger), sa.column("entity", sa.String), sa.column("scope", sa.String),
                      sa.column("created_by", sa.BigInteger), sa.column("updated_by", sa.BigInteger),
                      *(sa.column(f"can_{a}", sa.Boolean) for a in ACTIONS))


def upgrade() -> None:
    bind = op.get_bind()
    held: dict[int, dict[str, set[str]]] = {}
    for row in bind.execute(sa.select(PERMISSION)).mappings():
        held.setdefault(row["role_id"], {})[row["entity"]] = {a for a in ACTIONS if row[f"can_{a}"]}
    no_formula = set(bind.scalars(sa.select(ROLE.c.id).where(ROLE.c.code.in_(ROLES_WITHOUT_FORMULA))))
    rows = []
    for role_id, perms in held.items():
        for entity, sources in SOURCES.items():
            if entity == "bom_formula" and role_id in no_formula:
                continue
            got = {a for src, kept in sources for a in kept if a in perms.get(src, ())}
            if entity not in perms and "read" in got:
                rows.append({"role_id": role_id, "entity": entity, "scope": "all", "created_by": 0, "updated_by": 0,
                             **{f"can_{a}": a in got for a in ACTIONS}})
    if rows:
        op.bulk_insert(PERMISSION, rows)


def downgrade() -> None:
    op.execute(PERMISSION.delete().where(PERMISSION.c.entity.in_(tuple(SOURCES))))
