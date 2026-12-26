"""Lần nhập của đơn hàng sản xuất: số lần nhập duy nhất trong một dòng đơn.

Revision ID: sxdh833
Revises: sxdh832
Create Date: 2026-12-26

Rà ráp lượt ba của Agent 6: nhiều người cùng thêm lần nhập vào một dòng từng ra trùng số lần. Mã đã cấp số khi giữ khóa dòng
đơn; ràng buộc này là chốt chặn cuối. Dòng trùng có sẵn (nếu có) được đánh lại số theo thứ tự id trước khi thêm ràng buộc.
Chạy lại được.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "sxdh833"
down_revision: Union[str, None] = "sxdh832"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TABLE = "tab_production_receipt"
NAME = "uq_tab_production_receipt_line_no"


def _has_unique() -> bool:
    insp = sa.inspect(op.get_bind())
    return any(u["name"] == NAME for u in insp.get_unique_constraints(TABLE)) or \
        any(i["name"] == NAME for i in insp.get_indexes(TABLE))


def upgrade() -> None:
    if _has_unique():
        return
    bind = op.get_bind()
    dup_lines = [r[0] for r in bind.execute(sa.text(
        f"SELECT order_line_id FROM {TABLE} GROUP BY order_line_id, receipt_no HAVING COUNT(*) > 1"))]
    for line_id in sorted(set(dup_lines)):
        ids = [r[0] for r in bind.execute(sa.text(
            f"SELECT id FROM {TABLE} WHERE order_line_id = :line ORDER BY id"), {"line": line_id})]
        for no, rid in enumerate(ids, start=1):
            bind.execute(sa.text(f"UPDATE {TABLE} SET receipt_no = :no WHERE id = :id"), {"no": no, "id": rid})
    op.create_unique_constraint(NAME, TABLE, ["order_line_id", "receipt_no"])


def downgrade() -> None:
    if _has_unique():
        op.drop_constraint(NAME, TABLE, type_="unique")
