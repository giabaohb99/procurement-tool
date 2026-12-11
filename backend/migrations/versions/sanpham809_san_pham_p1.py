"""duoc-CR-809 — P1 phan San pham: ma, don vi, thuong hieu (cau truc + gop trung don vi + dien lui).

Revision ID: sanpham809
Revises: stock810
Create Date: 2026-12-11

Viet tay (da gọt tu autogenerate), KHONG import `app` — tu chua ban chup cua ba thu: ham chuan hoa ten
(`catalog/name_key.py`), bang don vi chuan (`catalog/standard_units.py`), ham dung `search_text`
(`product/search_text.py`). Bai kiem `test_san_pham_p1_*_cr809.py` so tung ban chup voi ban goc de khong lech.

CHAY LAI DUOC (B1). MySQL tu commit sau moi cau DDL, nen loi giua chung de lai luoc do do dang ma `alembic_version`
chua doi; `start.prod.sh` co `set -e` nen API se khoi dong lap chet neu migration khong chay lai duoc. Vi vay:
  * Buoc 0 CHI DOC, chay truoc moi DDL: dung nhom gop don vi va chung minh sau gop khong con trung ten (theo ca khoa
    so lan so sanh cua MySQL). Khong chung minh duoc thi `raise` kem danh sach ten KHI CHUA DUNG GI.
  * Moi buoc kiem ton tai (bang, cot, chi muc, khoa ngoai, unique) truoc khi lam; buoc du lieu chay lan hai khong
    doi them gi (gop: khong con nhom; chen don vi: co roi thi bo; dien lui: chi ghi dong co gia tri khac).
  * Sau moi buoc log `sanpham809 buoc N xong`. Bien moi truong `SANPHAM809_DUNG_SAU_BUOC=N` (CHI dung khi kiem) co y
    `raise` sau buoc N de thu "dung giua chung roi chay lai".

Cac buoc: 0 kiem trung (chi doc) · 1 tao `tab_product_brand` · 2 `tab_unit` them 5 cot · 3 gop trung don vi · 4 unique ten +
chi muc nhom · 5 don vi chuan · 6 `tab_supplier` 2 co · 7 `tab_product` noi 2 cot chu, them 15 cot, SAU DO 6 chi muc,
SAU DO 3 khoa ngoai (tao chi muc truoc de MySQL khong tu de chi muc an) · 8 dien lui `tab_product` · 9 log tong.

downgrade: bo 3 khoa ngoai TRUOC roi 6 chi muc (MySQL 1553 neu bo chi muc dang do khoa ngoai), 15 cot, cat `unit`,
`item_group` ve 25/50 ky tu, bo 2 co nha cung cap, bo unique + chi muc + 5 cot don vi, (KHONG bo `tab_product_brand`, bang cua `stock810`).
KHONG xoa don vi da chen o buoc 5 (vo hai, tranh xoa nham don vi nguoi dung tu tao cung ten); KHONG dung lai don vi
da gop o buoc 3.
"""
import logging
import os
import unicodedata
from datetime import datetime
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "sanpham809"
down_revision: Union[str, None] = "stock810"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_log = logging.getLogger("alembic.runtime.migration")

# ---------------------------------------------------------------------------
# Ban chup (khong import app). Bai kiem so voi ban goc.
# ---------------------------------------------------------------------------


def _fold_char(ch: str) -> str:
    if ch in "đĐ":
        return "d"
    base = "".join(c for c in unicodedata.normalize("NFD", ch) if not unicodedata.combining(c))
    return (base or ch).lower()


def normalize_name_key(text: str | None) -> str:
    """Ban chup `catalog/name_key.normalize_name_key`."""
    folded = "".join(_fold_char(c) for c in unicodedata.normalize("NFC", text or ""))
    return " ".join(folded.split())


def build_search_text(code, name, trade_name, invoice_name, hh_code, hh_name) -> str:
    """Ban chup `product/search_text.build_product_search_text`."""
    parts = [p for p in (code, name, trade_name, invoice_name, hh_code, hh_name) if p and p.strip()]
    return normalize_name_key(" ".join(parts))[:1200]


# (ten, nhom, he so ve goc, la goc, so nguyen, cac cach viet khac) — ban chup `catalog/standard_units.py`
STANDARD_UNITS = (
    ("Gram", 2, 1.0, True, False, ("g", "gr")),
    ("Kg", 2, 1000.0, False, False, ("kg",)),
    ("Tấn", 2, 1000000.0, False, False, ()),
    ("ML", 3, 1.0, True, False, ("ml",)),
    ("Lít", 3, 1000.0, False, False, ("l", "lit")),
    ("mm", 4, 1.0, True, False, ()),
    ("cm", 4, 10.0, False, False, ()),
    ("m", 4, 1000.0, False, False, ()),
    ("m2", 5, 1.0, True, False, ()),
    ("Cái", 1, None, False, True, ()),
    ("Bộ", 1, None, False, True, ()),
    ("Cây", 1, None, False, True, ()),
    ("Viên", 1, None, False, True, ()),
    ("Túi", 6, None, False, True, ("túi/gói",)),
    ("Chai", 6, None, False, True, ()),
    ("Thùng", 6, None, False, True, ()),
    ("Hộp", 6, None, False, True, ()),
    ("Bịch", 6, None, False, True, ()),
    ("Cuộn", 6, None, False, True, ()),
    ("Can", 6, None, False, True, ()),
    ("Xô", 6, None, False, True, ()),
    ("Gói", 6, None, False, True, ()),
    ("Lon", 6, None, False, True, ()),
    ("Bao", 6, None, False, True, ()),
)


def _alias_to_canon() -> dict[str, str]:
    """Khoa so cua moi cach viet (ke ca ten chuan) -> khoa so cua ten chuan."""
    out: dict[str, str] = {}
    for name, _c, _f, _b, _w, aliases in STANDARD_UNITS:
        canon = normalize_name_key(name)
        out[canon] = canon
        for a in aliases:
            out[normalize_name_key(a)] = canon
    return out


# ---------------------------------------------------------------------------
# Buoc du lieu (thuan, nhan `conn` de bai kiem SQLite nap tep nay va goi thang)
# ---------------------------------------------------------------------------


class _UnionFind:
    def __init__(self):
        self.parent: dict[int, int] = {}

    def find(self, x: int) -> int:
        self.parent.setdefault(x, x)
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[max(ra, rb)] = min(ra, rb)


def plan_unit_merge(conn) -> list[dict]:
    """Dung nhom gop don vi (CHI DOC) va chung minh sau gop khong con trung. Tra `[{keep, drop, name_keep, names_drop}]`.

    Nhom = hop (union-find) cua: cung khoa so; cung ten theo so sanh cua DB (self-join `a.name = b.name`, tuc
    collation cua MySQL, PAD SPACE); cach viet khac cua bang don vi chuan. Raise neu sau gop con trung.
    """
    rows = conn.execute(sa.text("SELECT id, name FROM tab_unit ORDER BY id")).fetchall()
    if not rows:
        return []
    alias = _alias_to_canon()
    by_id = {r[0]: r[1] for r in rows}
    uf = _UnionFind()
    by_key: dict[str, int] = {}
    for rid, name in rows:
        uf.find(rid)
        key = normalize_name_key(name)
        key = alias.get(key, key)
        if key in by_key:
            uf.union(by_key[key], rid)
        else:
            by_key[key] = rid
    # Nhom theo so sanh cua chinh DB (collation).
    pairs = conn.execute(sa.text(
        "SELECT a.id, b.id FROM tab_unit a JOIN tab_unit b ON a.name = b.name AND a.id < b.id")).fetchall()
    for a, b in pairs:
        uf.union(a, b)
    groups: dict[int, list[int]] = {}
    for rid in by_id:
        groups.setdefault(uf.find(rid), []).append(rid)
    standard_names = {n for n, *_ in STANDARD_UNITS}
    plan: list[dict] = []
    for ids in groups.values():
        if len(ids) < 2:
            continue
        ids.sort()
        exact = [i for i in ids if by_id[i] in standard_names]   # ten dung bang chuan (phan biet hoa thuong)
        keep = exact[0] if exact else ids[0]
        drop = [i for i in ids if i != keep]
        plan.append({"keep": keep, "drop": drop, "name_keep": by_id[keep], "names_drop": [by_id[i] for i in drop]})
    # Chung minh: tap con lai khong trung theo khoa so lan theo DB.
    dropped = {i for p in plan for i in p["drop"]}
    left = [(i, n) for i, n in by_id.items() if i not in dropped]
    seen: dict[str, str] = {}
    bad: list[str] = []
    for _i, n in left:
        k = normalize_name_key(n)
        if k in seen:
            bad.append(f"{seen[k]!r} / {n!r}")
        seen[k] = n
    still = [(a, b) for a, b in pairs if a not in dropped and b not in dropped]
    bad += [f"{by_id[a]!r} / {by_id[b]!r} (so sanh cua DB)" for a, b in still]
    if bad:
        raise RuntimeError(
            "sanpham809 buoc 0: don vi con trung ten sau khi gop, KHONG doi gi. Sua ten tren man Don vi tinh roi "
            "khoi dong lai: " + "; ".join(bad))
    return plan


def merge_duplicate_units(conn) -> dict:
    """Gop trung don vi (tep 01 muc 4.2 thu tu 1): sua `tab_product.unit` cua ma dang mang ten bi bo, roi xoa dong bi bo.

    `products_retargeted` dem so dong khop (MySQL so ci nen 'KG' khop 'Kg'). Chay lai khong con nhom nen khong doi gi. `tab_unit.id` chua co bang nao tro theo id (khoa ngoai them o buoc 7).
    """
    plan = plan_unit_merge(conn)
    retargeted = 0
    for p in plan:
        for old in p["names_drop"]:
            res = conn.execute(sa.text("UPDATE tab_product SET unit = :keep WHERE unit = :old"),
                               {"keep": p["name_keep"], "old": old})
            retargeted += res.rowcount or 0
        for did in p["drop"]:
            conn.execute(sa.text("DELETE FROM tab_unit WHERE id = :i"), {"i": did})
    return {"groups": len(plan), "dropped": sum(len(p["drop"]) for p in plan), "products_retargeted": retargeted,
            "plan": plan}


def ensure_standard_units(conn) -> dict:
    """Gan nhom, he so, goc, so nguyen cho don vi chuan co san (chi dong con nhom 0); chen don vi chua co.

    So bang khoa so (ke ca cach viet khac). Don vi chen: `code` = ten (neu trung ma thi `DVT<n>`), `created_by` = 0.
    """
    rows = conn.execute(sa.text("SELECT id, name, code, category FROM tab_unit ORDER BY id")).fetchall()
    alias = _alias_to_canon()
    by_canon: dict[str, tuple] = {}
    for r in rows:
        k = normalize_name_key(r[1])
        by_canon.setdefault(alias.get(k, k), r)
    codes = {normalize_name_key(r[2]) for r in rows}
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")   # chuoi: sqlite3 khong con adapter datetime mac dinh
    assigned = inserted = 0
    for name, cat, factor, is_base, whole, _al in STANDARD_UNITS:
        row = by_canon.get(normalize_name_key(name))
        params = {"cat": cat, "f": factor, "b": 1 if is_base else 0, "w": 1 if whole else 0}
        if row:
            if row[3] == 0:
                conn.execute(sa.text(
                    "UPDATE tab_unit SET category = :cat, factor_to_base = :f, is_base = :b, must_be_whole = :w "
                    "WHERE id = :i AND category = 0"), {**params, "i": row[0]})
                assigned += 1
            continue
        code, n = name, 0
        while normalize_name_key(code) in codes:
            n += 1
            code = f"DVT{n}"
        codes.add(normalize_name_key(code))
        conn.execute(sa.text(
            "INSERT INTO tab_unit (code, name, is_active, created_at, created_by, updated_at, updated_by, "
            "category, symbol, factor_to_base, is_base, must_be_whole) "
            "VALUES (:code, :name, 1, :now, 0, :now, 0, :cat, '', :f, :b, :w)"),
            {**params, "code": code, "name": name, "now": now})
        inserted += 1
    return {"assigned": assigned, "inserted": inserted}


def backfill_products(conn, batch: int = 1000) -> dict:
    """Dien lui `tab_product` (phase-01 muc 4.5). Chay lai chi ghi dong co gia tri khac, khong de len du lieu moi hon.

    * `stock_unit_id` / `item_group_id`: chi dong dang NULL va co chu; khop khoa so thi gan id va chep ten chuan.
      Phan loai tra theo TEN roi toi MA. Khong khop thi de NULL va dem.
    * `item_role`: khoa so phan loai bang `nl` thi 2 (chi nang len, khong ha); con lai giu nguyen (mac dinh 0).
    * `biz_status`: 1 neu `is_active`, nguoc lai 3 (chi dong lech; 2 tam ngung giu nguyen khi dang `is_active`).
    * `search_text`: dung lai khi khac.
    """
    units = {}
    for uid, name in conn.execute(sa.text("SELECT id, name FROM tab_unit ORDER BY id DESC")).fetchall():
        units[normalize_name_key(name)] = (uid, name)
    groups_by_name, groups_by_code = {}, {}
    for gid, name, code in conn.execute(sa.text("SELECT id, name, code FROM tab_item_group ORDER BY id DESC")).fetchall():
        groups_by_name[normalize_name_key(name)] = (gid, name)
        if code and code.strip():
            groups_by_code[normalize_name_key(code)] = (gid, name)

    stats = {"products": 0, "unit_matched": 0, "unit_unmatched": 0, "unit_text_changed": 0,
             "group_matched": 0, "group_unmatched": 0, "group_text_changed": 0,
             "role_material": 0, "biz_fixed": 0, "search_text_set": 0}
    rows = conn.execute(sa.text(
        "SELECT id, code, name, trade_name, invoice_name, hh_code, hh_name, item_group, unit, is_active, "
        "biz_status, item_role, stock_unit_id, item_group_id, search_text FROM tab_product ORDER BY id")).fetchall()
    stats["products"] = len(rows)
    updates: list[dict] = []
    for (pid, code, name, trade, inv, hhc, hhn, grp, unit, active, biz, role, su_id, ig_id, st) in rows:
        new: dict = {}
        if su_id is None and unit and unit.strip():
            hit = units.get(normalize_name_key(unit))
            if hit:
                new["stock_unit_id"] = hit[0]
                stats["unit_matched"] += 1
                if hit[1] != unit:
                    new["unit"] = hit[1]
                    stats["unit_text_changed"] += 1
            else:
                stats["unit_unmatched"] += 1
        group_key = normalize_name_key(grp)
        if ig_id is None and grp and grp.strip():
            hit = groups_by_name.get(group_key) or groups_by_code.get(group_key)
            if hit:
                new["item_group_id"] = hit[0]
                stats["group_matched"] += 1
                if hit[1] != grp:
                    new["item_group"] = hit[1]
                    stats["group_text_changed"] += 1
            else:
                stats["group_unmatched"] += 1
        if group_key == "nl" and role != 2:
            new["item_role"] = 2
            stats["role_material"] += 1
        want_biz = 1 if active else 3
        if (active and biz == 3) or (not active and biz != 3):
            new["biz_status"] = want_biz
            stats["biz_fixed"] += 1
        want_st = build_search_text(code, name, trade, inv, hhc, hhn)
        if want_st != (st or ""):
            new["search_text"] = want_st
            stats["search_text_set"] += 1
        if new:
            new["id"] = pid
            updates.append(new)
    # Gom theo bo cot de executemany.
    by_cols: dict[tuple, list[dict]] = {}
    for u in updates:
        by_cols.setdefault(tuple(sorted(k for k in u if k != "id")), []).append(u)
    for cols, items in by_cols.items():
        sql = sa.text("UPDATE tab_product SET " + ", ".join(f"{c} = :{c}" for c in cols) + " WHERE id = :id")
        for i in range(0, len(items), batch):
            conn.execute(sql, items[i:i + batch])
    return stats


# ---------------------------------------------------------------------------
# DDL co kiem ton tai
# ---------------------------------------------------------------------------


def _has_table(insp, t: str) -> bool:
    return t in insp.get_table_names()


def _cols(insp, t: str) -> dict:
    return {c["name"]: c for c in insp.get_columns(t)}


def _indexes(insp, t: str) -> set[str]:
    return {i["name"] for i in insp.get_indexes(t)} | {u["name"] for u in insp.get_unique_constraints(t)}


def _add_col(insp, table: str, col: sa.Column) -> None:
    if col.name not in _cols(insp, table):
        op.add_column(table, col)


def _fk_names(insp, table: str, cols: tuple[str, ...]) -> list[str]:
    return [f["name"] for f in insp.get_foreign_keys(table) if tuple(f["constrained_columns"]) in {(c,) for c in cols}]


def _done(n: int) -> None:
    _log.info("sanpham809 bước %s xong", n)
    stop = os.environ.get("SANPHAM809_DUNG_SAU_BUOC", "").strip()
    if stop.isdigit() and int(stop) == n:
        raise RuntimeError(f"sanpham809: cố ý dừng sau bước {n} (SANPHAM809_DUNG_SAU_BUOC, chỉ dùng khi kiểm)")


_PRODUCT_INDEXES = (
    ("ix_tab_product_role_active_code", ["item_role", "is_active", "code"]),
    ("ix_tab_product_group_active_code", ["item_group_id", "is_active", "code"]),
    ("ix_tab_product_brand_role", ["brand_id", "item_role"]),
    ("ix_tab_product_stock_unit", ["stock_unit_id"]),
    ("ix_tab_product_legal_name", ["legal_name_id"]),
    ("ix_tab_product_biz_design", ["biz_status", "design_status"]),
)
_PRODUCT_FKS = (
    ("fk_tab_product_item_group", "item_group_id", "tab_item_group"),
    ("fk_tab_product_stock_unit", "stock_unit_id", "tab_unit"),
    ("fk_tab_product_brand", "brand_id", "tab_product_brand"),
)


def upgrade() -> None:
    bind = op.get_bind()
    insp = sa.inspect(bind)

    # Buoc 0: kiem trung don vi, CHI DOC, truoc moi DDL.
    if _has_table(insp, "tab_unit"):
        plan_unit_merge(bind)
    _done(0)

    # Buoc 1: tab_product_brand
    if not _has_table(insp, "tab_product_brand"):
        op.create_table(
            "tab_product_brand",
            sa.Column("code", sa.String(25), nullable=False),
            sa.Column("name", sa.String(100), nullable=False),
            sa.Column("order_dept_code", sa.String(25), nullable=False, server_default=""),
            sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("1")),
            sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
            sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
            sa.Column("created_by", sa.BigInteger(), nullable=False, server_default="0"),
            sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
            sa.Column("updated_by", sa.BigInteger(), nullable=False, server_default="0"),
            sa.UniqueConstraint("code"),
        )
    _done(1)

    # Buoc 2: tab_unit them 5 cot
    insp = sa.inspect(bind)
    _add_col(insp, "tab_unit", sa.Column("category", sa.SmallInteger(), nullable=False, server_default="0"))
    _add_col(insp, "tab_unit", sa.Column("symbol", sa.String(25), nullable=False, server_default=""))
    _add_col(insp, "tab_unit", sa.Column("factor_to_base", sa.Numeric(24, 10), nullable=True))
    _add_col(insp, "tab_unit", sa.Column("is_base", sa.Boolean(), nullable=False, server_default=sa.text("0")))
    _add_col(insp, "tab_unit", sa.Column("must_be_whole", sa.Boolean(), nullable=False, server_default=sa.text("0")))
    _done(2)

    # Buoc 3: gop trung don vi
    merged = merge_duplicate_units(bind)
    _log.info("sanpham809 buoc 3: gop %s nhom don vi, bo %s dong, %s ma doi chu unit", merged["groups"],
              merged["dropped"], merged["products_retargeted"])
    _done(3)

    # Buoc 4: unique ten + chi muc nhom
    insp = sa.inspect(bind)
    existing = _indexes(insp, "tab_unit")
    if "uq_tab_unit_name" not in existing:
        op.create_unique_constraint("uq_tab_unit_name", "tab_unit", ["name"])
    if "ix_tab_unit_category_base" not in existing:
        op.create_index("ix_tab_unit_category_base", "tab_unit", ["category", "is_base"])
    _done(4)

    # Buoc 5: don vi chuan
    std = ensure_standard_units(bind)
    _done(5)

    # Buoc 6: tab_supplier 2 co
    insp = sa.inspect(bind)
    _add_col(insp, "tab_supplier", sa.Column("is_processor", sa.Boolean(), nullable=False, server_default=sa.text("0")))
    _add_col(insp, "tab_supplier", sa.Column("is_internal", sa.Boolean(), nullable=False, server_default=sa.text("0")))
    _done(6)

    # Buoc 7: tab_product — noi 2 cot chu, them 15 cot, 6 chi muc, ROI MOI 3 khoa ngoai
    insp = sa.inspect(bind)
    pcols = _cols(insp, "tab_product")
    for name, old in (("item_group", 100), ("unit", 100)):
        if pcols[name]["type"].length != old:
            op.alter_column("tab_product", name, existing_type=sa.String(pcols[name]["type"].length),
                            type_=sa.String(100), existing_nullable=False, existing_server_default=None)
    new_cols = [
        sa.Column("item_role", sa.SmallInteger(), nullable=False, server_default="0"),
        sa.Column("item_group_id", sa.BigInteger(), nullable=True),
        sa.Column("stock_unit_id", sa.BigInteger(), nullable=True),
        sa.Column("brand_id", sa.BigInteger(), nullable=True),
        sa.Column("legal_name_id", sa.BigInteger(), nullable=True),
        sa.Column("trade_name", sa.String(255), nullable=False, server_default=""),
        sa.Column("tax_code", sa.String(50), nullable=False, server_default=""),
        sa.Column("biz_status", sa.SmallInteger(), nullable=False, server_default="1"),
        sa.Column("design_status", sa.SmallInteger(), nullable=False, server_default="0"),
        sa.Column("legal_status", sa.SmallInteger(), nullable=False, server_default="0"),
        sa.Column("is_stock_item", sa.Boolean(), nullable=False, server_default=sa.text("1")),
        sa.Column("track_lot", sa.Boolean(), nullable=False, server_default=sa.text("0")),
        sa.Column("shelf_life_days", sa.Integer(), nullable=True),
        sa.Column("design_note", sa.String(500), nullable=False, server_default=""),
        sa.Column("search_text", sa.String(1200), nullable=False, server_default=""),
    ]
    for c in new_cols:
        _add_col(insp, "tab_product", c)
    insp = sa.inspect(bind)
    have = _indexes(insp, "tab_product")
    for iname, icols in _PRODUCT_INDEXES:
        if iname not in have:
            op.create_index(iname, "tab_product", icols)
    insp = sa.inspect(bind)
    have_fk = {(tuple(f["constrained_columns"]), f["referred_table"]) for f in insp.get_foreign_keys("tab_product")}
    for fname, col, ref in _PRODUCT_FKS:
        if ((col,), ref) not in have_fk:
            op.create_foreign_key(fname, "tab_product", ref, [col], ["id"], ondelete="RESTRICT")
    _done(7)

    # Buoc 8: dien lui
    stats = backfill_products(bind)
    _done(8)

    # Buoc 9: log tong
    _log.info(
        "sanpham809 buoc 9 tong: don vi gop %s nhom (bo %s dong, sua chu %s ma); don vi chuan gan nhom %s, chen %s; "
        "ma %s: khop don vi %s (khong khop %s, doi chu don vi %s), khop phan loai %s (khong khop %s, DOI CHU PHAN LOAI %s), "
        "gan loai 2 (NL) %s, sua biz_status %s, dung search_text %s",
        merged["groups"], merged["dropped"], merged["products_retargeted"], std["assigned"], std["inserted"],
        stats["products"], stats["unit_matched"], stats["unit_unmatched"], stats["unit_text_changed"],
        stats["group_matched"], stats["group_unmatched"], stats["group_text_changed"], stats["role_material"],
        stats["biz_fixed"], stats["search_text_set"])
    _done(9)


def downgrade() -> None:
    bind = op.get_bind()
    insp = sa.inspect(bind)

    if _has_table(insp, "tab_product"):
        # Bo khoa ngoai TRUOC, roi chi muc (MySQL 1553 neu bo chi muc dang do khoa ngoai).
        for fk in _fk_names(insp, "tab_product", ("item_group_id", "stock_unit_id", "brand_id")):
            op.drop_constraint(fk, "tab_product", type_="foreignkey")
        insp = sa.inspect(bind)
        have = _indexes(insp, "tab_product")
        for iname, _c in _PRODUCT_INDEXES:
            if iname in have:
                op.drop_index(iname, "tab_product")
        insp = sa.inspect(bind)
        pcols = _cols(insp, "tab_product")
        for cname in ("item_role", "item_group_id", "stock_unit_id", "brand_id", "legal_name_id", "trade_name",
                      "tax_code", "biz_status", "design_status", "legal_status", "is_stock_item", "track_lot",
                      "shelf_life_days", "design_note", "search_text"):
            if cname in pcols:
                op.drop_column("tab_product", cname)
        pcols = _cols(insp, "tab_product")
        for name, size in (("item_group", 50), ("unit", 25)):
            if pcols[name]["type"].length != size:
                cut = bind.execute(sa.text(f"UPDATE tab_product SET {name} = LEFT({name}, {size}) "
                                           f"WHERE CHAR_LENGTH({name}) > {size}")).rowcount
                if cut:
                    _log.warning("sanpham809 downgrade: cat %s dong cot %s ve %s ky tu", cut, name, size)
                op.alter_column("tab_product", name, existing_type=sa.String(pcols[name]["type"].length),
                                type_=sa.String(size), existing_nullable=False, existing_server_default=None)

    insp = sa.inspect(bind)
    if _has_table(insp, "tab_supplier"):
        scols = _cols(insp, "tab_supplier")
        for cname in ("is_processor", "is_internal"):
            if cname in scols:
                op.drop_column("tab_supplier", cname)

    insp = sa.inspect(bind)
    if _has_table(insp, "tab_unit"):
        have = _indexes(insp, "tab_unit")
        if "ix_tab_unit_category_base" in have:
            op.drop_index("ix_tab_unit_category_base", "tab_unit")
        if "uq_tab_unit_name" in have:
            op.drop_constraint("uq_tab_unit_name", "tab_unit", type_="unique")
        ucols = _cols(sa.inspect(bind), "tab_unit")
        for cname in ("category", "symbol", "factor_to_base", "is_base", "must_be_whole"):
            if cname in ucols:
                op.drop_column("tab_unit", cname)

    # KHONG bo `tab_product_brand`: bang nay do `stock810` (bao-CR-810, phan Kho) tao truoc va so kho tro khoa ngoai toi;
    # lui P1 chi bo phan cua P1. Buoc 1 o chieu len van giu kiem ton tai (bang da co thi bo qua).
