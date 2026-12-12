"""bao-CR-810 Kho phan A: mo hinh kho ba cap (doc/erp/kho/plans/261212-mo-hinh-kho-va-man-chi-tiet/plan.md muc 2, 7.1).

- `tab_warehouse`: `level` (0 kho tong, 1 kho vat ly, 2 kho con), `sub_kind` (loai kho con), dia chi va lien he
  (`ward`, `province`, `contact_email`, `receiving_hours`), `sort_order` (thu tu cot kho con).
- `tab_warehouse_item_group`: kho con nhan phan loai hang nao (plan ban 0.4 muc 2.3, M1), nhieu voi nhieu.
- Tao dong may tao: KHOTONG (cap 0); hai kho he thong cap 1: VANCHUYEN (Dang van chuyen, loai 4) voi kho con VANCHUYEN1,
  KHOCANG (Kho cang, loai 5) voi hai kho con KHOCANG1 *Hang ve cang* (Dung duoc) va KHOCANGQ *Cho thong quan* (Cho kiem).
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
_KIND_NONE, _KIND_USABLE, _KIND_PENDING_QC = 0, 1, 2
_TYPE_UNSET, _TYPE_TRANSIT, _TYPE_PORT = 0, 4, 5
_TOTAL = "KHOTONG"
#  (ma kho vat ly, ten, loai, thu tu, ((ma kho con, ten, loai kho con), ...))
_SYSTEM_SITES = (
    ("VANCHUYEN", "Đang vận chuyển", _TYPE_TRANSIT, 900, (("VANCHUYEN1", "Đang vận chuyển", _KIND_USABLE),)),
    ("KHOCANG", "Kho cảng", _TYPE_PORT, 910, (("KHOCANG1", "Hàng về cảng", _KIND_USABLE),
                                              ("KHOCANGQ", "Chờ thông quan", _KIND_PENDING_QC))),
)
_LINK = "tab_warehouse_item_group"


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
    for site_code, site_name, wtype, order, subs in _SYSTEM_SITES:
        site_id = _upsert(site_code, site_name, level=_LEVEL_SITE, sub_kind=_KIND_NONE, wtype=wtype, parent_id=total_id,
                          is_group=True, uses_ledger=False, sort_order=order)
        for index, (sub_code, sub_name, kind) in enumerate(subs):
            _upsert(sub_code, sub_name, level=_LEVEL_SUB, sub_kind=kind, wtype=_TYPE_UNSET, parent_id=site_id,
                    is_group=False, uses_ledger=True, sort_order=index + 1)
    if not _insp().has_table(_LINK):
        op.create_table(
            _LINK,
            sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
            sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
            sa.Column("created_by", sa.BigInteger(), nullable=False, server_default="0"),
            sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
            sa.Column("updated_by", sa.BigInteger(), nullable=False, server_default="0"),
            sa.Column("warehouse_id", sa.BigInteger(), sa.ForeignKey("tab_warehouse.id", ondelete="CASCADE"), nullable=False),
            sa.Column("item_group_id", sa.BigInteger(), sa.ForeignKey("tab_item_group.id", ondelete="CASCADE"), nullable=False),
            sa.UniqueConstraint("warehouse_id", "item_group_id", name="uq_tab_warehouse_item_group_pair"),
        )
        op.create_index("ix_tab_warehouse_item_group_group", _LINK, ["item_group_id"])


def downgrade() -> None:
    bind = op.get_bind()
    if _insp().has_table(_LINK):
        op.drop_table(_LINK)
    if _has_column("level"):
        codes = ([sub for *_, subs in _SYSTEM_SITES for sub, _, _ in subs] + [site for site, *_ in _SYSTEM_SITES] + [_TOTAL])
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
