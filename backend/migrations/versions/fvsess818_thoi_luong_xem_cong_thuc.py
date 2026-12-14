"""duoc-CR-818 — do thoi luong xem cong thuc dinh muc (bang `tab_formula_view_session`).

Revision ID: fvsess818
Revises: stock819
Create Date: 2026-12-14

Viet tay (da got tu autogenerate), KHONG import `app`. Mot bang may ghi `tab_formula_view_session`, nam chi muc. Khong khoa ngoai (ly do
o model: ban nhap xoa cung van giu phien; `tab_audit_log` phan vung nen MySQL cam khoa ngoai tro vao). KHONG co du lieu ban dau, KHONG
cham `tab_audit_log`.

CHAY LAI DUOC. MySQL tu commit sau moi cau DDL; `start.prod.sh` co `set -e` nen migration dang do lam API khoi dong lap chet.
  * Buoc 1: bang chua co thi tao bang MOT cau `create_table` (khong de lai bang do dang).
  * Buoc 2: bang co roi (dung bang `create_all` + `stamp`, hay chay do) thi bu chi muc thieu.
  * Sau moi buoc log `fvsess818 buoc N xong`; bien `FVSESS818_DUNG_SAU_BUOC=N` (CHI dung khi kiem) co y `raise` sau buoc N.
  * Ngay dau `upgrade` tren MySQL dat `lock_wait_timeout = 60` (mac dinh mot nam). Het han thi loi va CHAY LAI DUOC.

downgrade: bo bang neu co (chua co thi bo qua). Bang chi chua so do, khong dung bang nghiep vu nao nen lui khong mat du lieu nghiep vu.
"""
import logging
import os
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "fvsess818"
down_revision: Union[str, None] = "stock819"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_log = logging.getLogger("alembic.runtime.migration")
_TABLE = "tab_formula_view_session"

# (ten chi muc, cot) — de bu chi muc con thieu o bang da co.
_INDEXES: list[tuple[str, list[str]]] = [
    ("ix_fvs_bom_started", ["bom_id", "started_at"]),
    ("ix_fvs_user_started", ["user_id", "started_at"]),
    ("ix_fvs_view_audit", ["view_audit_id"]),
    ("ix_fvs_open_beat", ["end_reason", "last_beat_at"]),
    ("ix_fvs_started", ["started_at"]),
]


def _done(n: int) -> None:
    _log.info("fvsess818 bước %s xong", n)
    stop = os.environ.get("FVSESS818_DUNG_SAU_BUOC", "").strip()
    if stop.isdigit() and int(stop) == n:
        raise RuntimeError(f"fvsess818: cố ý dừng sau bước {n} (FVSESS818_DUNG_SAU_BUOC, chỉ dùng khi kiểm)")


def _create_table() -> None:
    op.create_table(
        _TABLE,
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("bom_id", sa.BigInteger(), nullable=False),
        sa.Column("view_audit_id", sa.BigInteger(), nullable=True),
        sa.Column("login_session_id", sa.BigInteger(), nullable=True),
        sa.Column("started_at", sa.DateTime(), nullable=False),
        sa.Column("last_beat_at", sa.DateTime(), nullable=False),
        sa.Column("ended_at", sa.DateTime(), nullable=True),
        sa.Column("active_ms", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("visible_ms", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("beat_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("end_reason", sa.SmallInteger(), nullable=False, server_default="0"),
        *[sa.Index(name, *cols) for name, cols in _INDEXES],
        mysql_charset="utf8mb4",
    )


def upgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "mysql":
        bind.execute(sa.text("SET SESSION lock_wait_timeout = 60"))
    if _TABLE not in sa.inspect(bind).get_table_names():
        _create_table()
    _done(1)
    have = {i["name"] for i in sa.inspect(bind).get_indexes(_TABLE)}
    for name, cols in _INDEXES:
        if name not in have:
            op.create_index(name, _TABLE, cols)
            _log.warning("fvsess818: bù chỉ mục %s", name)
    _done(2)


def downgrade() -> None:
    bind = op.get_bind()
    if _TABLE in sa.inspect(bind).get_table_names():
        rows = bind.execute(sa.text(f"SELECT COUNT(*) FROM {_TABLE}")).scalar() or 0
        if rows:
            _log.warning("fvsess818 downgrade: bỏ bảng %s đang có %s dòng", _TABLE, rows)
        op.drop_table(_TABLE)
