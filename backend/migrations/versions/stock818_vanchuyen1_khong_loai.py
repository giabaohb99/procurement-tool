"""bao-CR-810 Kho phan A: sua dong may tao VANCHUYEN1 o DB da chay ban dau cua stock815 (N5, N3 cua ban ra buoc 1).

- `sub_kind` = 0: o Dang van chuyen tinh trang cua dong quyet dinh, kho con khong mang loai (plan 2.2, M2).
- Ten *Hang dang di duong* thay *Dang van chuyen* (trung ten voi kho vat ly VANCHUYEN), chi khi ten con la ten may dat.
- Kho con cua VANCHUYEN, KHOCANG (cap 1) mang loai dia diem cua cha (4 / 5): ban dau cua stock815 de 0 (N1, N-a ban ra cum a).

Chi dung dong VANCHUYEN1 co cha la VANCHUYEN cap 1 (dong may tao). Chay lai duoc. Duong lui khong lam gi (gia tri cu sai).
Viet tay, khong import `app`.

Revision ID: stock818
Revises: gopsp817
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "stock818"
down_revision: Union[str, None] = "gopsp817"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    columns = {c["name"] for c in sa.inspect(bind).get_columns("tab_warehouse")}
    if "sub_kind" not in columns:
        return
    for parent_code, site_type in (("VANCHUYEN", 4), ("KHOCANG", 5)):
        bind.execute(sa.text(
            "UPDATE tab_warehouse SET warehouse_type = :t WHERE level = 2 AND parent_id IN"
            " (SELECT id FROM (SELECT id FROM tab_warehouse WHERE code = :c AND level = 1) AS p)"),
            {"t": site_type, "c": parent_code})
    sub_id = bind.execute(sa.text(
        "SELECT s.id FROM tab_warehouse s JOIN tab_warehouse p ON p.id = s.parent_id"
        " WHERE s.code = 'VANCHUYEN1' AND p.code = 'VANCHUYEN' AND p.level = 1")).scalar()
    if sub_id is None:
        return
    bind.execute(sa.text("UPDATE tab_warehouse SET sub_kind = 0 WHERE id = :id"), {"id": sub_id})
    bind.execute(sa.text("UPDATE tab_warehouse SET name = :n WHERE id = :id AND name = :old"),
                 {"id": sub_id, "n": "Hàng đang đi đường", "old": "Đang vận chuyển"})


def downgrade() -> None:
    pass
