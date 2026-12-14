"""bao-CR-810 Kho phan A: kho con cua kho he thong mang loai dia diem cua cha (N1, N-a ban ra cum a; N2-4 ban ra vong 2).

DB da chay `stock815` ban dau de kho con cua VANCHUYEN, KHOCANG o loai 0. Ma moi doc loai theo kho cha, nhung bao cao KB13 va man
phieu v2 con doc cot cua chinh kho con. Chep loai 4 / 5 xuong moi kho con (cap 2) cua VANCHUYEN, KHOCANG cap 1 (VANCHUYEN1, KHOCANG1,
KHOCANGQ). Chay lai duoc. Duong lui khong lam gi (gia tri cu sai). Viet tay, khong import `app`.

Revision ID: stock819
Revises: stock818
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "stock819"
down_revision: Union[str, None] = "stock818"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    columns = {c["name"] for c in sa.inspect(bind).get_columns("tab_warehouse")}
    if "level" not in columns:
        return
    for parent_code, site_type in (("VANCHUYEN", 4), ("KHOCANG", 5)):
        bind.execute(sa.text(
            "UPDATE tab_warehouse SET warehouse_type = :t WHERE level = 2 AND parent_id IN"
            " (SELECT id FROM (SELECT id FROM tab_warehouse WHERE code = :c AND level = 1) AS p)"),
            {"t": site_type, "c": parent_code})


def downgrade() -> None:
    pass
