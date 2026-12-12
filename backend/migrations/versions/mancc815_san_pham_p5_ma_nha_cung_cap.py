"""duoc-CR-815 — P5 phan San pham: ma theo nha cung cap (bang `tab_product_supplier_code`).

Revision ID: mancc815
Revises: dinhmuc814
Create Date: 2026-12-12

Viet tay (da got tu autogenerate), KHONG import `app`. Mot bang `tab_product_supplier_code` voi hai cot sinh kieu ao
(`default_slot`, `resolve_slot`) va ba khoa duy nhat (`uq_tab_psc_pair`, `uq_tab_psc_default`, `uq_tab_psc_resolve`), ba khoa ngoai
RESTRICT (ma, nha cung cap, don vi ben ho). Hai cot `is_processor`, `is_internal` cua `tab_supplier` da co tu `sanpham809`.
KHONG co du lieu ban dau, KHONG co dau phien ban o `tab_setting`.

GHIM COLLATION `utf8mb4_unicode_ci` trong `create_table` (may chu mac dinh `utf8mb4_0900_ai_ci`, khac o khoang trang cuoi va chu D co gach):
khoa duy nhat doi nghia theo moi truong neu bang ke thua mac dinh.

CHAY LAI DUOC. MySQL tu commit sau moi cau DDL; `start.prod.sh` co `set -e` nen migration dang do lam API khoi dong lap chet.
  * Buoc 1: bang chua co thi tao bang MOT cau `create_table` (khong de lai bang do dang).
  * Buoc 2: bang co roi (dung bang `create_all` + `stamp`, hay chay do) thi bu chi muc thieu va KIEM COLLATION cot `supplier_item_code`;
    khac `utf8mb4_unicode_ci` thi `ALTER TABLE ... MODIFY` (bang moi, nho).
  * Sau moi buoc log `mancc815 buoc N xong`; bien `MANCC815_DUNG_SAU_BUOC=N` (CHI dung khi kiem) co y `raise` sau buoc N.
  * Ngay dau `upgrade` tren MySQL dat `lock_wait_timeout = 60` (mac dinh mot nam: mot giao dich dai giu `tab_product`, `tab_supplier`,
    `tab_unit` se lam buoc tao bang co khoa ngoai cho vo han, `start.prod.sh` treo chu khong loi). Het han thi loi va CHAY LAI DUOC;
    cach go: `SHOW PROCESSLIST`, tim giao dich giu khoa (celery, Adminer, ban `api` cu), dung no roi khoi dong lai `api`.

downgrade: bo `tab_product_supplier_code` neu co (chua co thi bo qua). Khong dung bang cu nao nen lui khong mat du lieu ngoai bang nay.
"""
import logging
import os
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "mancc815"
down_revision: Union[str, None] = "dinhmuc814"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_log = logging.getLogger("alembic.runtime.migration")
_TABLE = "tab_product_supplier_code"
_COLLATION = "utf8mb4_unicode_ci"

# (ten chi muc, cot, unique) — de bu chi muc con thieu o bang da co.
_INDEXES: list[tuple[str, list[str], bool]] = [
    ("uq_tab_psc_pair", ["supplier_id", "supplier_item_code", "product_id", "stock_condition"], True),
    ("uq_tab_psc_default", ["product_id", "supplier_id", "stock_condition", "default_slot"], True),
    ("uq_tab_psc_resolve", ["supplier_id", "supplier_item_code", "stock_condition", "resolve_slot"], True),
    ("ix_tab_psc_status", ["status"], False),
]


def _done(n: int) -> None:
    _log.info("mancc815 bước %s xong", n)
    stop = os.environ.get("MANCC815_DUNG_SAU_BUOC", "").strip()
    if stop.isdigit() and int(stop) == n:
        raise RuntimeError(f"mancc815: cố ý dừng sau bước {n} (MANCC815_DUNG_SAU_BUOC, chỉ dùng khi kiểm)")


def _index_names(insp) -> set[str]:
    return {i["name"] for i in insp.get_indexes(_TABLE)} | {u["name"] for u in insp.get_unique_constraints(_TABLE)}


def _create_table() -> None:
    op.create_table(
        _TABLE,
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("created_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("product_id", sa.BigInteger(), nullable=False),
        sa.Column("supplier_id", sa.BigInteger(), nullable=False),
        sa.Column("supplier_item_code", sa.String(100), nullable=False, server_default=""),
        sa.Column("supplier_item_name", sa.String(255), nullable=False, server_default=""),
        sa.Column("supplier_unit_id", sa.BigInteger(), nullable=True),
        sa.Column("conversion_factor", sa.Numeric(18, 6), nullable=False, server_default="1"),
        sa.Column("stock_condition", sa.SmallInteger(), nullable=False, server_default="1"),
        sa.Column("is_default", sa.Boolean(), nullable=False, server_default=sa.text("0")),
        sa.Column("status", sa.SmallInteger(), nullable=False, server_default="1"),
        sa.Column("approved_at", sa.DateTime(), nullable=True),
        sa.Column("approved_by", sa.BigInteger(), nullable=True),
        sa.Column("note", sa.String(500), nullable=False, server_default=""),
        sa.Column("default_slot", sa.SmallInteger(), sa.Computed("CASE WHEN is_default = 1 THEN 1 END", persisted=False), nullable=True),
        sa.Column("resolve_slot", sa.SmallInteger(),
                  sa.Computed("CASE WHEN status = 2 AND supplier_item_code <> '' THEN 1 END", persisted=False), nullable=True),
        sa.UniqueConstraint("supplier_id", "supplier_item_code", "product_id", "stock_condition", name="uq_tab_psc_pair"),
        sa.UniqueConstraint("product_id", "supplier_id", "stock_condition", "default_slot", name="uq_tab_psc_default"),
        sa.UniqueConstraint("supplier_id", "supplier_item_code", "stock_condition", "resolve_slot", name="uq_tab_psc_resolve"),
        sa.Index("ix_tab_psc_status", "status"),
        sa.ForeignKeyConstraint(["product_id"], ["tab_product.id"], name="fk_tab_psc_product", ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["supplier_id"], ["tab_supplier.id"], name="fk_tab_psc_supplier", ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["supplier_unit_id"], ["tab_unit.id"], name="fk_tab_psc_unit", ondelete="RESTRICT"),
        mysql_charset="utf8mb4",
        mysql_collate=_COLLATION,
    )


def _fix_collation(bind) -> None:
    """Bang co san: cot `supplier_item_code` khong dung collation da ghim thi sua (bang moi, nho)."""
    current = bind.execute(sa.text(
        "SELECT COLLATION_NAME FROM information_schema.COLUMNS WHERE TABLE_SCHEMA = DATABASE() "
        "AND TABLE_NAME = :t AND COLUMN_NAME = 'supplier_item_code'"), {"t": _TABLE}).scalar()
    if current and current != _COLLATION:
        _log.warning("mancc815: cột supplier_item_code đang collation %s, sửa thành %s", current, _COLLATION)
        op.execute(sa.text(
            f"ALTER TABLE {_TABLE} MODIFY supplier_item_code VARCHAR(100) CHARACTER SET utf8mb4 COLLATE {_COLLATION} "
            "NOT NULL DEFAULT ''"))


def upgrade() -> None:
    bind = op.get_bind()
    mysql = bind.dialect.name == "mysql"
    if mysql:
        # Tao bang co khoa ngoai toi `tab_product`... doi khoa sieu du lieu cua bang cha; mac dinh mot nam. Dat ngay tu dau.
        bind.execute(sa.text("SET SESSION lock_wait_timeout = 60"))
    insp = sa.inspect(bind)
    if _TABLE not in insp.get_table_names():
        _create_table()
    _done(1)
    insp = sa.inspect(bind)
    have = _index_names(insp)
    for name, cols, unique in _INDEXES:
        if name not in have:
            op.create_index(name, _TABLE, cols, unique=unique)
            _log.warning("mancc815: bù chỉ mục %s", name)
    if mysql:
        _fix_collation(bind)
    _done(2)


def downgrade() -> None:
    bind = op.get_bind()
    if _TABLE in sa.inspect(bind).get_table_names():
        rows = bind.execute(sa.text(f"SELECT COUNT(*) FROM {_TABLE}")).scalar() or 0
        if rows:
            _log.warning("mancc815 downgrade: bỏ bảng %s đang có %s dòng", _TABLE, rows)
        op.drop_table(_TABLE)
