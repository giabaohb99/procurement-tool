"""dung bu tab_product.search_text (duoc-CR-823): chi giu mot LIKE tren cot nay nen moi ma phai co chuoi tim kiem dung

Danh sach san pham (`GET /api/products?search=`) truoc day OR them bon LIKE tren code, name, hh_code, hh_name de chac ma
nao `search_text` thieu van tim thay. Bay gio chi con MOT LIKE tren `search_text` (nhanh gap doi o 60.000 ma). Moi duong ghi
qua ORM da dung chuoi nay (bo dong bo `before_flush`), nhung duong ghi tay (SQL tho cua `update_invoice_name.py`, dump cu)
co the de lai dong lech. Migration nay chi sua dong lech; chay lai bao nhieu lan cung duoc (dong dung thi khong ghi).

Khong raise sau DDL (khong co DDL), khong dung bang / cot nao ngoai `tab_product`. Ban chup ham dung chuoi cua
`product/search_text.py` (khong import `app`), bai kiem `test_san_pham_cr823_loc_va_xep.py` so voi ban goc.

Revision ID: cr823stxt
Revises: gopfv821
Create Date: 2026-12-14
"""
import logging
import unicodedata
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "cr823stxt"
down_revision: Union[str, Sequence[str], None] = "gopfv821"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_log = logging.getLogger("alembic.runtime.migration")
_BATCH = 1000


def _fold_char(ch: str) -> str:
    """Ban chup `core/text_fold.fold_char`."""
    if ch in "đĐ":
        return "d"
    base = "".join(c for c in unicodedata.normalize("NFD", ch) if not unicodedata.combining(c))
    return (base or ch).lower()


def build_search_text(code, name, trade_name, invoice_name, hh_code, hh_name) -> str:
    """Ban chup `product/search_text.build_product_search_text` (nối, bỏ dấu, gộp khoảng trắng, cắt 1.200)."""
    parts = [p for p in (code, name, trade_name, invoice_name, hh_code, hh_name) if p and p.strip()]
    folded = "".join(_fold_char(c) for c in unicodedata.normalize("NFC", " ".join(parts)))
    return " ".join(folded.split())[:1200]


def backfill_search_text(conn) -> int:
    """Dung lai `search_text` cho dong lech; tra so dong da sua. Chay lai an toan."""
    insp = sa.inspect(conn)
    if "tab_product" not in insp.get_table_names() or "search_text" not in {c["name"] for c in insp.get_columns("tab_product")}:
        return 0
    changed = 0
    last_id = 0
    select = sa.text("SELECT id, code, name, trade_name, invoice_name, hh_code, hh_name, search_text FROM tab_product "
                     "WHERE id > :last ORDER BY id LIMIT :n")
    update = sa.text("UPDATE tab_product SET search_text = :st WHERE id = :id")
    while True:
        rows = conn.execute(select, {"last": last_id, "n": _BATCH}).fetchall()
        if not rows:
            break
        fixes = []
        for pid, code, name, trade, inv, hhc, hhn, current in rows:
            want = build_search_text(code, name, trade, inv, hhc, hhn)
            if want != (current or ""):
                fixes.append({"st": want, "id": pid})
        if fixes:
            conn.execute(update, fixes)
            changed += len(fixes)
        last_id = rows[-1][0]
    _log.info("cr823stxt: dung bu search_text cho %s ma", changed)
    return changed


def upgrade() -> None:
    backfill_search_text(op.get_bind())


def downgrade() -> None:
    pass   # du lieu dung bu dung duoc cho ca ban cu; khong co gi de hoan
