"""bao-CR-810 Kho phase-02 (ban ra phan A, N2): tinh trang nhan cua phieu gui NHAP.

Phieu nhap da lap cung kho vat ly vao kho con Loi (may ghi `to_condition` = Loi), roi doi Kho den sang kho vat ly khac (hoac
stock822 xep sang dang gui) van giu `to_condition` Loi: hang tot vao Dang van chuyen thanh hang loi. Tu ban nay may dat
`to_condition` = `condition` khi kho nhan la kho con cua Dang van chuyen; migration nay sua cac dong nhap da lech.

Chi phieu chuyen NHAP, khong phai phieu huy, kho nhan la kho con cua Dang van chuyen. In so phieu de chu du an duyet. Chay lai
duoc, lan hai khong doi them. Duong lui: khong lam gi (khong biet gia tri cu, va gia tri cu la sai). Viet tay, khong import `app`.

Revision ID: stock823
Revises: stock822
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "stock823"
down_revision: Union[str, None] = "stock822"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

LEVEL_SITE, LEVEL_SUB = 1, 2
TYPE_TRANSIT = 4
DOC_TRANSFER = 3
DRAFT = 1


def plan(conn) -> list[tuple]:
    """Danh sach (id dong, so phieu) can sua (khong ghi)."""
    rows = conn.execute(sa.text(
        "SELECT l.id AS line_id, d.code, d.doc_no FROM tab_stock_doc_line l "
        "JOIN tab_stock_doc d ON d.id = l.doc_id "
        "JOIN tab_warehouse w ON w.id = d.to_warehouse_id "
        "JOIN tab_warehouse s ON s.id = w.parent_id "
        "WHERE d.doc_type = :t AND d.status = :st AND d.reverses_doc_id IS NULL "
        "AND w.level = :sub AND s.level = :site AND s.warehouse_type = :transit "
        "AND COALESCE(NULLIF(l.to_condition, 0), 1) <> COALESCE(NULLIF(l.condition, 0), 1) "
        "ORDER BY d.id, l.id"),
        {"t": DOC_TRANSFER, "st": DRAFT, "sub": LEVEL_SUB, "site": LEVEL_SITE, "transit": TYPE_TRANSIT}).mappings().all()
    return [(r["line_id"], r["doc_no"] or r["code"]) for r in rows]


def apply(conn) -> list[tuple]:
    items = plan(conn)
    for line_id, _ in items:
        conn.execute(sa.text("UPDATE tab_stock_doc_line SET to_condition = tab_stock_doc_line.condition WHERE id = :i"),
                     {"i": line_id})
    return items


def upgrade() -> None:
    items = apply(op.get_bind())
    numbers = ", ".join(sorted({str(n) for _, n in items}))
    print(f"[stock823] dong phieu gui nhap sua tinh trang nhan: {len(items)}" + (f" ({numbers})" if numbers else ""))


def downgrade() -> None:
    pass
