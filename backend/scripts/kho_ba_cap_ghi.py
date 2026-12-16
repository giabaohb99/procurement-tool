# -*- coding: utf-8 -*-
"""Bước GHI của việc xếp kho sang mô hình ba cấp (bao-CR-810 phần A, plan bản 0.5 mục 7.2).

Đi sau `kho_ba_cap_xep_loai.py` (bước chỉ in) và dùng lại đúng hàm `classify()` của nó, nên hai bảng luôn khớp nhau.
Mặc định CHỈ IN việc sẽ làm; thêm `--apply` mới ghi. Chạy ở DB local trước; DB dev / prod phải hỏi chủ dự án.

    docker compose exec -T api python scripts/kho_ba_cap_ghi.py                 # xem trước
    docker compose exec -T api python scripts/kho_ba_cap_ghi.py --apply         # ghi

Việc làm, theo thứ tự:
1. Kho chưa có loại địa điểm thì gán loại theo bảng `SITE_TYPE_GUESS` (tự quyết, in ra để duyệt; không có trong bảng thì
   bỏ qua kho đó, không đoán).
2. Kho tổng cũ và kho chưa dùng không cha → kho vật lý dưới Kho tổng.
3. Kho đã dùng không cha → tạo kho vật lý mới (mã bỏ dấu viết hoa), dòng cũ làm kho con *Dùng được* đầu tiên của nó. Mã
   dòng cũ giữ nguyên vì ĐMH, YCMH, sổ kho trỏ theo mã và theo id; tên cũ chép vào `alias`.
4. Kho con cũ của kho tổng cũ: đổi tên theo mẫu khi tên cũ chỉ rõ loại (NL, VTBB, BTP, TP).
5. Thêm kho con theo mẫu còn thiếu (ghép theo loại, không theo tên).
6. Gắn phân loại hàng cho kho con Nguyên liệu và Bao bì của nhà máy (bảng `tab_warehouse_item_group`).
7. Dời mức tối thiểu và gán thủ kho từ kho con lên kho vật lý; trùng khóa thì giữ dòng đã có ở kho vật lý, in ra.
Không dời tồn: hàng nằm sai kho con thì in ra để người phụ trách ghi nhận chuyển nội bộ trên màn.
Mọi kho con sau bước này BẬT SỔ (`uses_stock_ledger`); chạy ở DB dev / prod là bật sổ hàng loạt, phải hỏi chủ dự án.
"""
import argparse
import sys

sys.path.insert(0, "/app")
sys.path.insert(0, "/app/scripts")

import app.core.all_models  # noqa: E402,F401
from app.core.code_format import to_plain_code  # noqa: E402
from app.core.database import SessionLocal  # noqa: E402
from app.core.stock_codes import SUB_TEMPLATES, SubWarehouseKind, WarehouseLevel, WarehouseType  # noqa: E402
from app.modules.catalog.model import ItemGroup, Warehouse, WarehouseItemGroup, WarehouseKeeper  # noqa: E402
from app.modules.product.model import Product  # noqa: E402
from app.modules.stock.model import StockBalance, StockLevel  # noqa: E402
from app.modules.stock.warehouse_admin import _inherit, _new_sub, suggest_sub_code  # noqa: E402
from app.modules.stock.warehouse_tree import mirror_legacy_flags  # noqa: E402
from app.modules.supplier.model import Supplier  # noqa: E402
from kho_ba_cap_xep_loai import classify  # noqa: E402

ACTOR_ID = 1

#  Loại địa điểm cho kho cũ chưa phân loại (tự quyết của bước xếp kho local 14/12/2026; sửa bảng này nếu chủ dự án đổi).
SITE_TYPE_GUESS = {
    "Dego Cần Thơ": WarehouseType.COMPANY,
    "Kho Lab Dego": WarehouseType.COMPANY,
    "Agama": WarehouseType.PROCESSOR,
    "Pesticidex": WarehouseType.PROCESSOR,
    "Kho Dr. Xanh": WarehouseType.TRADING,
    "Kho B18": WarehouseType.TRADING,
    "Kho C1-2": WarehouseType.TRADING,
    "Kho F49 - Icare": WarehouseType.TRADING,
}

#  Tên kho con cũ → tên mẫu (chỉ khi mã cũ nói rõ loại).
RENAME_BY_PREFIX = {"NL_": "Nguyên liệu", "VTBB_": "Bao bì", "BTP_": "Bán thành phẩm", "TP_": "Thành phẩm"}

#  Phân loại hàng → kho con của nhà máy. Nhóm không phải hàng (Vận chuyển, Hàng sẵn / không sẵn kho NCC) bỏ ra.
RAW_GROUP_CODES = {"PL008", "PL014", "PL015", "PL070"}
NOT_GOODS_GROUP_CODES = {"PL025", "PL072", "PL073"}


def _log(msg: str) -> None:
    print(msg)


def _template_name_for_old(w: Warehouse) -> str | None:
    for prefix, name in RENAME_BY_PREFIX.items():
        if (w.code or "").upper().startswith(prefix):
            return name
    return None


def _make_site(db, w: Warehouse, wtype: int, total: Warehouse) -> None:
    if int(w.level if w.level is not None else -1) == int(WarehouseLevel.SITE) and w.parent_id == total.id:
        #  Đã là kho vật lý (lần chạy trước tạo, hoặc người dùng đã sửa tên): chạy lại không đặt lại tên theo mã (dev 16/12/2026,
        #  `AGAMAVL` mất tên *Agama*).
        return
    w.level = int(WarehouseLevel.SITE)
    w.sub_kind = int(SubWarehouseKind.NONE)
    w.parent_id = total.id
    w.warehouse_type = int(wtype)
    _short_name(w, w.code)
    w.updated_by = ACTOR_ID
    mirror_legacy_flags(w)


def _short_name(site: Warehouse, short: str) -> None:
    """Tên kho vật lý là tên ngắn (mã cũ, vd *Hà Long*) để làm tiêu đề cột Kho tổng; tên pháp lý dài chép vào `alias`."""
    if site.name and site.name != short and not site.alias:
        site.alias = site.name
    site.name = short


def _supplier_for(db, name: str) -> int | None:
    row = db.query(Supplier.id).filter(Supplier.name == name).all()
    return row[0][0] if len(row) == 1 else None


def _free_site_code(db, base: str) -> str:
    #  So mã không phân biệt hoa thường (collation MySQL): `AGAMA` trùng `Agama` cũ nên lấy `AGAMAVL`.
    base = (base or "KHO")[:20]
    for code in [base, base + "VL"] + [f"{base}VL{n}" for n in range(2, 100)]:
        if db.query(Warehouse.id).filter(Warehouse.code == code).first() is None:
            return code
    raise SystemExit(f"Không tìm được mã kho vật lý trống cho {base}")


def run(db, apply: bool) -> None:
    result = classify(db)
    by_id = result["by_id"]
    total = db.query(Warehouse).filter(Warehouse.code == "KHOTONG").one()
    sites: dict[str, Warehouse] = {}

    # 1-3. kho vật lý
    for item in result["plan"]:
        w = by_id[item["id"]]
        if w.code in ("KHOTONG", "VANCHUYEN", "VANCHUYEN1", "KHOCANG", "KHOCANG1", "KHOCANGQ"):
            continue
        wtype = int(w.warehouse_type or 0) or int(SITE_TYPE_GUESS.get(w.code, 0))
        if item["level"] == 1:
            if not wtype:
                _log(f"BỎ QUA {w.code}: chưa có loại địa điểm, không đoán")
                continue
            _make_site(db, w, wtype, total)
            sites[w.code] = w
            _log(f"Kho vật lý: {w.code} ({w.name}), loại {WarehouseType(wtype).name}")
    for new in result["new_sites"]:
        old = db.query(Warehouse).filter(Warehouse.code == new["from"]).one()
        wtype = int(new["warehouse_type"] or 0) or int(SITE_TYPE_GUESS.get(old.code, 0))
        if not wtype:
            _log(f"BỎ QUA {old.code}: chưa có loại địa điểm, không đoán")
            continue
        code = _free_site_code(db, to_plain_code(old.code))
        site = Warehouse(code=code, name=old.name, address=old.address or "", is_active=old.is_active, level=int(WarehouseLevel.SITE),
                         sub_kind=int(SubWarehouseKind.NONE), parent_id=total.id, warehouse_type=wtype,
                         company_id=old.company_id, supplier_id=old.supplier_id, contact_name=old.contact_name or "",
                         contact_phone=old.contact_phone or "", misa_code="", sort_order=0,
                         created_by=ACTOR_ID, updated_by=ACTOR_ID)
        _short_name(site, old.code)
        if wtype == int(WarehouseType.PROCESSOR) and site.supplier_id is None:
            site.supplier_id = _supplier_for(db, site.alias or old.name)
        mirror_legacy_flags(site)
        db.add(site)
        db.flush()
        sites[new["code"]] = site
        old.parent_id = site.id
        old.level = int(WarehouseLevel.SUB)
        old.sub_kind = int(SubWarehouseKind.USABLE)
        old.alias = old.alias or old.name
        first_name = SUB_TEMPLATES.get(wtype, (("Dùng được", None),))[0][0]
        old.name = first_name
        old.sort_order = 1
        old.uses_stock_ledger = True
        old.updated_by = ACTOR_ID
        _inherit(site, old)
        mirror_legacy_flags(old)
        _log(f"Kho vật lý mới: {code} ({site.name}, {site.alias}); kho cũ {old.code} thành kho con {first_name}"
             + ("" if site.supplier_id or wtype != int(WarehouseType.PROCESSOR) else " (CHƯA ghép được nơi gia công)"))

    # 4. kho con cũ của kho tổng cũ
    for wid, (site_code, kind) in result["sub_target"].items():
        w = by_id[wid]
        site = sites.get(site_code)
        if site is None or w.parent_id != site.id:
            continue
        w.level = int(WarehouseLevel.SUB)
        w.sub_kind = int(kind)
        new_name = _template_name_for_old(w)
        if new_name and w.name != new_name:
            w.alias = w.alias or w.name
            w.name = new_name
        template_order = {name: i + 1 for i, (name, _k) in enumerate(SUB_TEMPLATES.get(int(site.warehouse_type or 0), ()))}
        w.sort_order = template_order.get(w.name, w.sort_order or 0)
        #  Mô hình ba cấp: mọi kho con ghi sổ kho mới (BẬT SỔ). Ở DB dev / prod đây là việc phải hỏi chủ dự án trước khi chạy.
        w.uses_stock_ledger = True
        _inherit(site, w)
        mirror_legacy_flags(w)
        w.updated_by = ACTOR_ID
        _log(f"Kho con: {w.code} → {w.name} (thuộc {site.code})")
    db.flush()

    # 5. kho con mẫu còn thiếu
    for site in sites.values():
        subs = db.query(Warehouse).filter(Warehouse.parent_id == site.id).all()
        have_names = {s.name for s in subs}
        have_kinds = [int(s.sub_kind or 0) for s in subs]
        taken: set[str] = set()
        order = max([int(s.sort_order or 0) for s in subs] or [0])
        for name, kind in SUB_TEMPLATES.get(int(site.warehouse_type or 0), ()):
            if name in have_names:
                continue
            if int(kind) != int(SubWarehouseKind.USABLE) and int(kind) in have_kinds:
                continue
            if int(kind) == int(SubWarehouseKind.USABLE) and int(site.warehouse_type) != int(WarehouseType.COMPANY) \
                    and int(SubWarehouseKind.USABLE) in have_kinds:
                continue
            code = suggest_sub_code(db, site, int(kind), taken)
            taken.add(code)
            order += 1
            _new_sub(db, site, code=code, name=name, kind=int(kind), sort_order=order, actor_id=ACTOR_ID)
            _log(f"  + kho con {code} {name} ở {site.code}")
    db.flush()

    # 6. phân loại hàng cho Nguyên liệu / Bao bì của nhà máy
    groups = db.query(ItemGroup).all()
    raw_ids = [g.id for g in groups if g.code in RAW_GROUP_CODES]
    pack_ids = [g.id for g in groups if g.code not in RAW_GROUP_CODES | NOT_GOODS_GROUP_CODES]
    for site in sites.values():
        if int(site.warehouse_type or 0) != int(WarehouseType.COMPANY):
            continue
        for sub in db.query(Warehouse).filter(Warehouse.parent_id == site.id):
            ids = raw_ids if sub.name == "Nguyên liệu" else pack_ids if sub.name == "Bao bì" else []
            have = {r.item_group_id for r in db.query(WarehouseItemGroup).filter(WarehouseItemGroup.warehouse_id == sub.id)}
            for gid in ids:
                if gid not in have:
                    db.add(WarehouseItemGroup(warehouse_id=sub.id, item_group_id=gid, created_by=ACTOR_ID, updated_by=ACTOR_ID))
            if ids:
                _log(f"Phân loại hàng: {sub.code} {sub.name} nhận {len(ids)} nhóm")
    db.flush()

    # 7. dời mức tối thiểu, gán thủ kho lên kho vật lý
    moved = kept = 0
    for lv in db.query(StockLevel).all():
        sub = db.get(Warehouse, lv.warehouse_id)
        if sub is None or int(sub.level or 0) != int(WarehouseLevel.SUB) or not sub.parent_id:
            continue
        clash = (db.query(StockLevel).filter(StockLevel.warehouse_id == sub.parent_id, StockLevel.product_id == lv.product_id,
                                             StockLevel.brand_key == lv.brand_key).first())
        if clash is not None:
            kept += 1
            _log(f"  Mức trùng ở kho vật lý, giữ dòng cũ: {lv.product_code} ({sub.code} {lv.min_qty} bỏ, giữ {clash.min_qty})")
            db.delete(lv)
            continue
        lv.warehouse_id = sub.parent_id
        moved += 1
        db.flush()
    for kp in db.query(WarehouseKeeper).all():
        sub = db.get(Warehouse, kp.warehouse_id)
        if sub is not None and int(sub.level or 0) == int(WarehouseLevel.SUB) and sub.parent_id:
            kp.warehouse_id = sub.parent_id
    _log(f"Mức tối thiểu: dời {moved} dòng lên kho vật lý, bỏ {kept} dòng trùng")

    # 8. thứ tự cột ở Kho tổng: nhà máy, rồi nơi gia công, rồi thương mại; trong nhóm theo tên
    rank = {int(WarehouseType.COMPANY): 100, int(WarehouseType.PROCESSOR): 200, int(WarehouseType.TRADING): 300}
    for i, site in enumerate(sorted(sites.values(), key=lambda s: (rank.get(int(s.warehouse_type or 0), 900), s.name or ""))):
        site.sort_order = rank.get(int(site.warehouse_type or 0), 900) + i
    db.flush()

    # in hàng nằm sai kho con (không dời)
    group_of_sub: dict[int, set[int]] = {}
    for row in db.query(WarehouseItemGroup).all():
        group_of_sub.setdefault(row.warehouse_id, set()).add(row.item_group_id)
    for b in db.query(StockBalance).filter(StockBalance.qty != 0):
        p = db.query(Product).filter(Product.code == b.product_code).first()
        accepted = group_of_sub.get(b.warehouse_id)
        if p is None or p.item_group_id is None:
            _log(f"  Chưa có phân loại hàng, để nguyên: {b.product_code} ở kho con id {b.warehouse_id}")
        elif accepted is not None and p.item_group_id not in accepted:
            _log(f"  Hàng nằm sai kho con (ghi nhận chuyển nội bộ trên màn): {b.product_code} ở kho con id {b.warehouse_id}")

    if apply:
        db.commit()
        _log("ĐÃ GHI.")
    else:
        db.rollback()
        _log("CHỈ IN, CHƯA GHI (thêm --apply để ghi).")


def main() -> None:
    parser = argparse.ArgumentParser(description="Ghi việc xếp kho sang mô hình ba cấp.")
    parser.add_argument("--apply", action="store_true", help="Ghi thật (mặc định chỉ in)")
    args = parser.parse_args()
    db = SessionLocal()
    try:
        run(db, args.apply)
    finally:
        db.close()


if __name__ == "__main__":
    main()
