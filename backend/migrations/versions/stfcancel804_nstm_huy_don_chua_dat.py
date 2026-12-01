"""bao-CR-804 — ba vai tro nhan vien thu mua duoc Huy don mua hang (chi don chua dat hang).

Revision ID: stfcancel804
Revises: prtrail803
Create Date: 2026-12-01

Vi sao: chu du an chot 01/12/2026 cho nhan vien thu mua tu huy don mua hang minh phu trach, khi moi dong con Chua dat hang,
da Huy don, hoac Tam ngung tu luc chua dat. Dieu kien dong nam o `purchase_order/controller.cancel_po` (nguoi co quyen Huy ma
KHONG co quyen Duyet DMH); migration nay chi bat co `can_cancel` tren khoa `purchase_order`.

upgrade (CHI DU LIEU): vai tro co ma trong `ROLE_CODES` va DA CO dong `purchase_order` thi bat `can_cancel`, giu nguyen pham vi
va cac co khac. Vai tro khong ton tai (vd `pur_staff_degooranic` chi co tren prod) thi bo qua. Chay lai vo hai.

downgrade: tat lai `can_cancel` cua dung cac dong do.

VIET TAY, KHONG autogenerate. Chay duoc tren MySQL 8 va SQLite (bai kiem `test_nstm_huy_don_chua_dat_cr804.py`).
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "stfcancel804"
down_revision: Union[str, None] = "prtrail803"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

#  Nhan vien thu mua, Nhan vien thu mua nha may, Nhan vien thu mua phong.
ROLE_CODES = ("pur_staff", "pur_staff_degooranic", "pur_dept_staff")
ENTITY = "purchase_order"

_ROLE = sa.table("tab_role", sa.column("id", sa.BigInteger), sa.column("code", sa.String))
_PERMISSION = sa.table("tab_permission", sa.column("role_id", sa.BigInteger), sa.column("entity", sa.String),
                       sa.column("can_cancel", sa.Boolean))


def _set_cancel(value: bool) -> int:
    conn = op.get_bind()
    role_ids = [r[0] for r in conn.execute(sa.select(_ROLE.c.id).where(_ROLE.c.code.in_(ROLE_CODES))).all()]
    if not role_ids:
        return 0
    result = conn.execute(sa.update(_PERMISSION)
                          .where(_PERMISSION.c.entity == ENTITY, _PERMISSION.c.role_id.in_(role_ids))
                          .values(can_cancel=value))
    return result.rowcount or 0


def upgrade() -> None:
    print(f"[stfcancel804] bat Huy don mua hang cho {_set_cancel(True)} dong quyen")


def downgrade() -> None:
    print(f"[stfcancel804] tat Huy don mua hang cho {_set_cancel(False)} dong quyen")
