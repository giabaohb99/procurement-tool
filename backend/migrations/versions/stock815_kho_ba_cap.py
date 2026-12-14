"""bao-CR-810 Kho phan A: mo hinh kho ba cap (doc/erp/kho/plans/261212-mo-hinh-kho-va-man-chi-tiet/plan.md muc 2, 7.1).

- `tab_warehouse`: `level` (0 kho tong, 1 kho vat ly, 2 kho con), `sub_kind` (loai kho con), dia chi va lien he
  (`ward`, `province`, `contact_email`, `receiving_hours`), `sort_order` (thu tu cot kho con).
- `tab_warehouse_item_group`: kho con nhan phan loai hang nao (plan ban 0.4 muc 2.3, M1), nhieu voi nhieu.
- Tao dong may tao: KHOTONG (cap 0); hai kho he thong cap 1: VANCHUYEN (Dang van chuyen, loai 4) voi kho con VANCHUYEN1,
  KHOCANG (Kho cang, loai 5) voi hai kho con KHOCANG1 *Hang ve cang* (Dung duoc) va KHOCANGQ *Cho thong quan* (Cho kiem).
- Dong co truoc giu `level` = 2, `sub_kind` = 0; script chuyen du lieu cu xep lai (chay thu, chu du an duyet roi moi ghi).

Chi THEM; moi cot moi co `server_default`. Chay lai duoc: kiem ton tai truoc khi tao. Ma da co ma KHONG phai dong may tao (cap,
cha khac mong doi, vi du kho nguoi dung tu dat ma KHOCANG) thi DUNG migration kem cau bao ma, khong ghi de (N4 cua ban ra buoc 1).
Duong lui chi xoa dong may tao (dung cap, dung cha; FK RESTRICT chan neu da co phieu / ton tro vao) roi bo cot.
VANCHUYEN1 khong mang loai kho con (0): o Dang van chuyen tinh trang cua dong quyet dinh (plan 2.2, M2; N5).
Viet tay, khong import `app`.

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


def _columns() -> list:
    """Cot moi, dung moi lan goi (khong dung `Column.copy()` da cu o SQLAlchemy 2.0)."""
    return [
        sa.Column("level", sa.SmallInteger(), nullable=False, server_default="2"),
        sa.Column("sub_kind", sa.SmallInteger(), nullable=False, server_default="0"),
        sa.Column("ward", sa.String(100), nullable=False, server_default=""),
        sa.Column("province", sa.String(100), nullable=False, server_default=""),
        sa.Column("contact_email", sa.String(255), nullable=False, server_default=""),
        sa.Column("receiving_hours", sa.String(100), nullable=False, server_default=""),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
    ]

#  Khop `app/core/stock_codes.py` (WarehouseLevel, SubWarehouseKind, WarehouseType, *_CODE).
_LEVEL_TOTAL, _LEVEL_SITE, _LEVEL_SUB = 0, 1, 2
_KIND_NONE, _KIND_USABLE, _KIND_PENDING_QC = 0, 1, 2
_TYPE_UNSET, _TYPE_TRANSIT, _TYPE_PORT = 0, 4, 5
_TOTAL = "KHOTONG"
#  (ma kho vat ly, ten, loai, thu tu, ((ma kho con, ten, loai kho con), ...))
_SYSTEM_SITES = (
    ("VANCHUYEN", "Đang vận chuyển", _TYPE_TRANSIT, 900, (("VANCHUYEN1", "Hàng đang đi đường", _KIND_NONE),)),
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


def _ours(code: str, level: int, parent_id):
    """Id cua dong may tao (dung ma, dung cap, dung cha); None neu chua co. Ma da co ma lech cap / cha: tra -1."""
    row = op.get_bind().execute(sa.text(f"SELECT id, level, parent_id FROM {_TABLE} WHERE code = :c"), {"c": code}).first()
    if row is None:
        return None
    if int(row[1]) == level and (row[2] if row[2] is None else int(row[2])) == parent_id:
        return int(row[0])
    return -1


def _upsert(code: str, name: str, *, level: int, sub_kind: int, wtype: int, parent_id, is_group: bool,
            uses_ledger: bool, sort_order: int) -> int:
    """Tao dong theo ma; ma da co thi dat lai cap / loai / cha (khong doi ten nguoi dung da sua)."""
    bind = op.get_bind()
    values = {"c": code, "n": name, "lv": level, "sk": sub_kind, "wt": wtype, "p": parent_id, "g": int(is_group),
              "u": int(uses_ledger), "so": sort_order}
    found = _ours(code, level, parent_id)
    if found == -1:
        raise RuntimeError(
            f"stock815: tab_warehouse da co ma {code} nhung khong phai dong may tao (cap / kho cha khac). Doi ma kho do "
            "tren man danh muc kho roi chay lai migration; migration khong ghi de kho cua nguoi dung.")
    if found is None:
        bind.execute(sa.text(
            f"INSERT INTO {_TABLE} (code, name, address, is_active, created_by, updated_by, level, sub_kind, warehouse_type,"
            " parent_id, is_group, uses_stock_ledger, sort_order)"
            " VALUES (:c, :n, '', 1, 0, 0, :lv, :sk, :wt, :p, :g, :u, :so)"), values)
        return int(_find(code))
    bind.execute(sa.text(
        f"UPDATE {_TABLE} SET sub_kind = :sk, warehouse_type = :wt, is_group = :g, uses_stock_ledger = :u WHERE id = :id"),
        {**values, "id": found})
    return int(found)


def upgrade() -> None:
    for column in _columns():
        if not _has_column(column.name):
            op.add_column(_TABLE, column)
    total_id = _upsert(_TOTAL, "Kho tổng", level=_LEVEL_TOTAL, sub_kind=_KIND_NONE, wtype=_TYPE_UNSET, parent_id=None,
                       is_group=True, uses_ledger=False, sort_order=0)
    for site_code, site_name, wtype, order, subs in _SYSTEM_SITES:
        site_id = _upsert(site_code, site_name, level=_LEVEL_SITE, sub_kind=_KIND_NONE, wtype=wtype, parent_id=total_id,
                          is_group=True, uses_ledger=False, sort_order=order)
        for index, (sub_code, sub_name, kind) in enumerate(subs):
            _upsert(sub_code, sub_name, level=_LEVEL_SUB, sub_kind=kind, wtype=wtype, parent_id=site_id,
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
        ids = []
        total_id = _ours(_TOTAL, _LEVEL_TOTAL, None)
        if total_id and total_id > 0:
            for site_code, _, _, _, subs in _SYSTEM_SITES:
                site_id = _ours(site_code, _LEVEL_SITE, total_id)
                if site_id and site_id > 0:
                    ids += [i for i in (_ours(sub, _LEVEL_SUB, site_id) for sub, _, _ in subs) if i and i > 0]
                    ids.append(site_id)
            ids.append(total_id)   # chi dong may tao; kho nguoi dung trung ma khong bi xoa
        if ids:
            id_list = ", ".join(str(int(i)) for i in ids)
            #  Kho khac da duoc script xep vao kho tong / kho he thong: go cha truoc khi xoa.
            bind.execute(sa.text(f"UPDATE {_TABLE} SET parent_id = NULL WHERE parent_id IN ({id_list}) AND id NOT IN ({id_list})"))
            for wid in ids:   # con truoc, cha sau (thu tu `codes`)
                bind.execute(sa.text(f"DELETE FROM {_TABLE} WHERE id = :id"), {"id": wid})
    for column in reversed(_columns()):
        if _has_column(column.name):
            op.drop_column(_TABLE, column.name)
