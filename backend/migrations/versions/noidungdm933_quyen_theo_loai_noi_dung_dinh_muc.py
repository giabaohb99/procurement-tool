"""duoc-CR-933: quyền định mức theo từng loại nội dung, phạm vi theo người lập.

Revision ID: noidungdm933
Revises: gopdev930
Create Date: 2026-12-29

Không ai mất hay thêm quyền lúc nâng cấp:
  * trước đây `bom`, `bom_formula` không lọc theo dòng nên ô Phạm vi của chúng không có tác dụng; nay có, nên đặt về *Tất cả*;
  * trước đây ai có `bom.write` (hay `bom.create`) và xem được phần bán thành phẩm thì sửa, lập được phần đó, kể cả khi hai quyền nằm ở
    hai vai trò của cùng một người: vai cho xem được thêm `bom_formula.write` khi chính nó, hoặc một người đang giữ nó, có quyền sửa hay lập;
  * nguyên liệu, phụ gia tách khỏi `bom_formula` thành khóa `bom_material`: chép đúng quyền đang có của `bom_formula`.
Chạy lại được: vai trò đã có dòng `bom_material` thì bỏ qua cả phần chép.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "noidungdm933"
down_revision: Union[str, None] = "gopdev930"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

ACTIONS = ("read", "create", "write", "delete", "approve", "cancel", "print", "export", "import")
BASE, FORMULA, MATERIAL = "bom", "bom_formula", "bom_material"
PERMISSION = sa.table("tab_permission", sa.column("id", sa.BigInteger), sa.column("role_id", sa.BigInteger), sa.column("entity", sa.String),
                      sa.column("scope", sa.String), sa.column("created_by", sa.BigInteger), sa.column("updated_by", sa.BigInteger),
                      *(sa.column(f"can_{a}", sa.Boolean) for a in ACTIONS))


USER_ROLE = sa.table("tab_user_role", sa.column("user_id", sa.BigInteger), sa.column("role_id", sa.BigInteger))


def _list_editing_roles(bind) -> set[int]:
    """Vai trò có quyền sửa / lập định mức, cùng mọi vai trò khác của những người đang giữ chúng."""
    direct = set(bind.scalars(sa.select(PERMISSION.c.role_id).where(PERMISSION.c.entity == BASE,
                                                                    sa.or_(PERMISSION.c.can_write.is_(True), PERMISSION.c.can_create.is_(True)))))
    if not direct:
        return set()
    editors = sa.select(USER_ROLE.c.user_id).where(USER_ROLE.c.role_id.in_(direct))
    return direct | set(bind.scalars(sa.select(USER_ROLE.c.role_id).where(USER_ROLE.c.user_id.in_(editors))))


def upgrade() -> None:
    bind = op.get_bind()
    editing = _list_editing_roles(bind)
    held: dict[int, dict[str, dict]] = {}
    for row in bind.execute(sa.select(PERMISSION).where(PERMISSION.c.entity.in_((BASE, FORMULA, MATERIAL)))).mappings():
        held.setdefault(row["role_id"], {})[row["entity"]] = dict(row)
    rows = []
    for role_id, perms in held.items():
        if MATERIAL in perms:
            continue
        for entity in (BASE, FORMULA):
            if entity in perms:
                bind.execute(PERMISSION.update().where(PERMISSION.c.id == perms[entity]["id"]).values(scope="all"))
        if FORMULA not in perms:
            continue
        reads = bool(perms[FORMULA]["can_read"])
        writes = reads and role_id in editing
        bind.execute(PERMISSION.update().where(PERMISSION.c.id == perms[FORMULA]["id"]).values(can_write=writes))
        rows.append({"role_id": role_id, "entity": MATERIAL, "scope": "all", "created_by": 0, "updated_by": 0,
                     **{f"can_{a}": {"read": reads, "write": writes}.get(a, False) for a in ACTIONS}})
    if rows:
        op.bulk_insert(PERMISSION, rows)


def downgrade() -> None:
    op.execute(PERMISSION.delete().where(PERMISSION.c.entity == MATERIAL))
