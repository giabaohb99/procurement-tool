"""bao-CR-810 Kho phan A: mo hinh kho ba cap (doc/erp/kho/plans/261212-mo-hinh-kho-va-man-chi-tiet/plan.md muc 2, 7.1).

- `tab_warehouse`: `level` (0 kho tong, 1 kho vat ly, 2 kho con), `sub_kind` (loai kho con), dia chi va lien he
  (`ward`, `province`, `contact_email`, `receiving_hours`), `sort_order` (thu tu cot kho con).
- Tao ba dong may tao: KHOTONG (cap 0), hai kho he thong cap 1 VANCHUYEN (Dang van chuyen, loai 4) va KHOCANG (Kho cang,
  loai 5), moi kho he thong mot kho con VANCHUYEN1 / KHOCANG1 (loai Dung duoc, dung so kho).
- Dong co truoc giu `level` = 2, `sub_kind` = 0; script chuyen du lieu cu xep lai (chay thu, chu du an duyet roi moi ghi).

Chi THEM; moi cot moi co `server_default`. Chay lai duoc: kiem ton tai truoc khi tao; ma da co thi nhan dong do va dat lai cap,
loai, cha. Duong lui xoa ba dong (FK RESTRICT chan neu da co phieu / ton tro vao) roi bo cot. Viet tay, khong import `app`.

Revision ID: stock815
Revises: stock814
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "stock815"
down_revision: Union[str, None] = "stock814"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_TABLE = "tab_warehouse"
_COLUMNS = (
    sa.Column("level", sa.SmallInteger(), nullable=False, server_default="2"),
    sa.Column("sub_kind", sa.SmallInteger(), nullable=False, server_default="0"),
    sa.Column("ward", sa.String(100), nullable=False, server_default=""),
    sa.Column("province", sa.String(100), nullable=False, server_default=""),
    sa.Column("contact_email", sa.String(255), nullable=False, server_default=""),
    sa.Column("receiving_hours", sa.String(100), nullable=False, server_default=""),
    sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
)

#  Khop `app/core/stock_codes.py` (WarehouseLevel, SubWarehouseKind, WarehouseType, *_CODE).
_LEVEL_TOTAL, _LEVEL_SITE, _LEVEL_SUB = 0, 1, 2
_KIND_NONE, _KIND_USABLE = 0, 1
_TYPE_UNSET, _TYPE_TRANSIT, _TYPE_PORT = 0, 4, 5
_TOTAL = "KHOTONG"
#  (ma kho vat ly, ten, loai, ma kho con, ten kho con, thu tu)
_SYSTEM_SITES = (
    ("VANCHUYEN", "Đang vận chuyển", _TYPE_TRANSIT, "VANCHUYEN1", "Đang vận chuyển", 900),
    ("KHOCANG", "Kho cảng", _TYPE_PORT, "KHOCANG1", "Kho cảng", 910),
)


def _insp():
    return sa.inspect(op.get_bind())


def _has_column(column: str) -> bool:
    return any(c["name"] == column for c in _insp().get_columns(_TABLE))


def _find(code: str):
    return op.get_bind().execute(sa.text(f"SELECT id FROM {_TABLE} WHERE code = :c"), {"c": code}).scalar()


def _upsert(code: str, name: str, *, level: int, sub_kind: int, wtype: int, parent_id, is_group: bool,
            uses_ledger: bool, sort_order: int) -> int:
    """Tao dong theo ma; ma da co thi dat lai cap / loai / cha (khong doi ten nguoi dung da sua)."""
    bind = op.get_bind()
    values = {"c": code, "n": name, "lv": level, "sk": sub_kind, "wt": wtype, "p": parent_id, "g": int(is_group),
              "u": int(uses_ledger), "so": sort_order}
    found = _find(code)
    if found is None:
        bind.execute(sa.text(
            f"INSERT INTO {_TABLE} (code, name, address, is_active, created_by, updated_by, level, sub_kind, warehouse_type,"
            " parent_id, is_group, uses_stock_ledger, sort_order)"
            " VALUES (:c, :n, '', 1, 0, 0, :lv, :sk, :wt, :p, :g, :u, :so)"), values)
        return int(_find(code))
    bind.execute(sa.text(
        f"UPDATE {_TABLE} SET level = :lv, sub_kind = :sk, warehouse_type = :wt, parent_id = :p, is_group = :g,"
        " uses_stock_ledger = :u, sort_order = :so WHERE id = :id"), {**values, "id": found})
    return int(found)


def upgrade() -> None:
    for column in _COLUMNS:
        if not _has_column(column.name):
            op.add_column(_TABLE, column.copy())
    total_id = _upsert(_TOTAL, "Kho tổng", level=_LEVEL_TOTAL, sub_kind=_KIND_NONE, wtype=_TYPE_UNSET, parent_id=None,
                       is_group=True, uses_ledger=False, sort_order=0)
    for site_code, site_name, wtype, sub_code, sub_name, order in _SYSTEM_SITES:
        site_id = _upsert(site_code, site_name, level=_LEVEL_SITE, sub_kind=_KIND_NONE, wtype=wtype, parent_id=total_id,
                          is_group=True, uses_ledger=False, sort_order=order)
        _upsert(sub_code, sub_name, level=_LEVEL_SUB, sub_kind=_KIND_USABLE, wtype=_TYPE_UNSET, parent_id=site_id,
                is_group=False, uses_ledger=True, sort_order=0)


def downgrade() -> None:
    bind = op.get_bind()
    if _has_column("level"):
        codes = [sub for _, _, _, sub, _, _ in _SYSTEM_SITES] + [site for site, *_ in _SYSTEM_SITES] + [_TOTAL]
        ids = [i for i in (_find(c) for c in codes) if i is not None]
        if ids:
            id_list = ", ".join(str(int(i)) for i in ids)
            #  Kho khac da duoc script xep vao kho tong / kho he thong: go cha truoc khi xoa.
            bind.execute(sa.text(f"UPDATE {_TABLE} SET parent_id = NULL WHERE parent_id IN ({id_list}) AND id NOT IN ({id_list})"))
            for wid in ids:   # con truoc, cha sau (thu tu `codes`)
                bind.execute(sa.text(f"DELETE FROM {_TABLE} WHERE id = :id"), {"id": wid})
    for column in reversed(_COLUMNS):
        if _has_column(column.name):
            op.drop_column(_TABLE, column.name)
