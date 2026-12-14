# -*- coding: utf-8 -*-
"""Bảng xếp loại mọi dòng `tab_warehouse` sang mô hình kho ba cấp (bao-CR-810 phần A, plan bản 0.4 mục 7.2, N13).

CHỈ IN, KHÔNG GHI. Chủ dự án duyệt bảng này rồi mới làm bước ghi (bước ghi viết sau, chạy ở DB thử local trước; DB dev / prod
phải hỏi chủ dự án). Chạy trong container api, sau migration `stock815`:

    docker compose exec -T api python scripts/kho_ba_cap_xep_loai.py            # bảng chữ
    docker compose exec -T api python scripts/kho_ba_cap_xep_loai.py --csv /tmp/xep_loai_kho.csv

Bảng có năm phần:
1. Mọi dòng kho: cấp, cha, loại kho con, công ty đề xuất và cách xử lý (máy ĐOÁN, phải duyệt):
   - kho `is_group` không cha → kho vật lý; kho `is_group` nằm dưới kho tổng khác → kho gom để xem, in ra để quyết;
   - kho thường có cha là kho tổng cũ → kho con của kho vật lý đó; `is_defect` → Lỗi; còn lại → Dùng được;
   - kho trung chuyển cũ → kho con của Đang vận chuyển, hoặc Kho cảng nếu tên có chữ *cảng*;
   - kho thường không cha, đã dùng (phiếu, tồn, ĐMH, YCMH, tồn Thu mua) → tạo kho vật lý mới cùng tên, dòng cũ làm kho con Dùng
     được (sổ, phiếu cũ giữ nguyên vì trỏ `warehouse_id` của dòng cũ); chưa dùng → thành kho vật lý luôn.
2. Kho con theo mẫu còn thiếu ở mỗi kho vật lý (ghép theo LOẠI, không theo tên).
3. Dòng tồn có tình trạng ngược loại kho con → phiếu chuyển nội bộ dời về đúng kho con (C3).
4. Mức tối thiểu, gán thủ kho đang gắn ở kho sẽ thành kho con → dời lên kho vật lý.
5. Kho con nhận phân loại hàng nào, gợi ý từ ĐMH cũ (M1).
"""
import argparse
import csv
import sys
import unicodedata
from collections import defaultdict
from decimal import Decimal

sys.path.insert(0, "/app")

import app.core.all_models  # noqa: E402,F401
from app.core.database import SessionLocal  # noqa: E402
from app.core.product_codes import StockCondition  # noqa: E402
from app.core.stock_codes import (SUB_TEMPLATES, SUB_WAREHOUSE_KIND_LABELS, WAREHOUSE_TYPE_LABELS, SubWarehouseKind,  # noqa: E402
                                  WarehouseLevel, WarehouseType)
from app.modules.catalog.model import ItemGroup, Warehouse, WarehouseKeeper  # noqa: E402
from app.modules.stock.model import StockBalance, StockDoc, StockLevel  # noqa: E402

KIND_LABEL = {int(k): v for k, v in SUB_WAREHOUSE_KIND_LABELS.items()}
TYPE_LABEL = {int(k): v for k, v in WAREHOUSE_TYPE_LABELS.items()}


def _plain(text: str) -> str:
    return unicodedata.normalize("NFD", text or "").encode("ascii", "ignore").decode().lower()


def _used_codes(db) -> set[str]:
    """Mã kho đang có trong ĐMH, YCMH, tồn Thu mua (theo mã kho)."""
    codes: set[str] = set()
    from app.modules.purchase_order.model import POItem

    codes |= {c for (c,) in db.query(POItem.warehouse_code).distinct() if c}
    try:
        from app.modules.purchase_request.model import PRItem
        codes |= {c for (c,) in db.query(PRItem.warehouse_code).distinct() if c}
    except (ImportError, AttributeError):
        pass
    try:
        from app.modules.inventory.model import Inventory
        column = getattr(Inventory, "warehouse_code", None)
        if column is not None:
            codes |= {c for (c,) in db.query(column).distinct() if c}
    except ImportError:
        pass
    return codes


def classify(db) -> dict:
    rows = db.query(Warehouse).order_by(Warehouse.id).all()
    by_id = {w.id: w for w in rows}
    doc_ids = {w for col in (StockDoc.warehouse_id, StockDoc.to_warehouse_id, StockDoc.dest_warehouse_id)
               for (w,) in db.query(col).distinct() if w}
    stock_ids = {w for (w,) in db.query(StockBalance.warehouse_id).filter(StockBalance.qty != 0).distinct()}
    used_codes = _used_codes(db)
    transit = db.query(Warehouse).filter(Warehouse.code == "VANCHUYEN").first()
    port = db.query(Warehouse).filter(Warehouse.code == "KHOCANG").first()

    plan, new_sites = [], []
    sub_target: dict[int, tuple[str, int]] = {}      # id kho sẽ thành kho con → (khóa kho vật lý, loại)
    for w in rows:
        level = int(w.level if w.level is not None else WarehouseLevel.SUB)
        used = w.id in doc_ids or w.id in stock_ids or w.code in used_codes
        parent = by_id.get(w.parent_id) if w.parent_id else None
        item = {"id": w.id, "code": w.code, "name": w.name, "old": _old_flags(w, parent), "used": "có" if used else "",
                "level": "", "parent": "", "kind": "", "company_id": w.company_id or "", "action": ""}
        if level in (int(WarehouseLevel.TOTAL), int(WarehouseLevel.SITE)) or w.code in ("VANCHUYEN1", "KHOCANG1", "KHOCANGQ"):
            item.update(level=level, parent=parent.code if parent else "", kind=KIND_LABEL.get(int(w.sub_kind or 0), ""),
                        action="Dòng máy tạo (stock815): giữ nguyên")
        elif int(w.warehouse_type or 0) == int(WarehouseType.TRANSIT) and not w.is_group:
            target = port if "cang" in _plain(w.name) else transit
            item.update(level=2, parent=target.code if target else "?", kind=KIND_LABEL[1],
                        action=f"Kho trung chuyển cũ → kho con của {target.name if target else '?'} (DUYỆT theo tên)")
            if target:
                sub_target[w.id] = (target.code, int(SubWarehouseKind.USABLE))
        elif w.is_group and parent is not None and parent.is_group:
            item.update(level="?", parent=parent.code, action="Kho tổng cũ nằm dưới kho tổng khác: gom để xem hay địa điểm? DUYỆT")
        elif w.is_group:
            wtype = int(w.warehouse_type or 0)
            item.update(level=1, parent="KHOTONG",
                        action="Kho tổng cũ → kho vật lý" + ("" if wtype else " (chưa có loại địa điểm: DUYỆT chọn loại)"))
        elif parent is not None and parent.is_group:
            kind = int(SubWarehouseKind.DEFECT) if w.is_defect else int(SubWarehouseKind.USABLE)
            item.update(level=2, parent=parent.code, kind=KIND_LABEL[kind], company_id=parent.company_id or w.company_id or "",
                        action="Kho con của kho tổng cũ → kho con của kho vật lý" + (" (kho lỗi cũ)" if w.is_defect else ""))
            sub_target[w.id] = (parent.code, kind)
        elif used:
            kind = int(SubWarehouseKind.DEFECT) if w.is_defect else int(SubWarehouseKind.USABLE)
            site_code = (w.code + "VL")[:25]
            item.update(level=2, parent=f"{site_code} (mới)", kind=KIND_LABEL[kind],
                        action="Kho đã dùng, không cha → tạo kho vật lý mới cùng tên, dòng này làm kho con (DUYỆT)")
            new_sites.append({"code": site_code, "name": w.name, "warehouse_type": int(w.warehouse_type or 0), "from": w.code})
            sub_target[w.id] = (site_code, kind)
        else:
            item.update(level=1, parent="KHOTONG", action="Kho chưa dùng, không cha → kho vật lý, máy tạo kho con theo mẫu")
        plan.append(item)
    return {"plan": plan, "new_sites": new_sites, "sub_target": sub_target, "by_id": by_id}


def _old_flags(w: Warehouse, parent) -> str:
    flags = [TYPE_LABEL.get(int(w.warehouse_type or 0), "")]
    if w.is_group:
        flags.append("kho tổng")
    if w.is_defect:
        flags.append("kho lỗi")
    if w.uses_stock_ledger:
        flags.append("có sổ")
    if parent is not None:
        flags.append(f"cha {parent.code}")
    return ", ".join(f for f in flags if f)


def missing_template_subs(result: dict) -> list[dict]:
    """Kho con theo mẫu còn thiếu ở mỗi kho vật lý sẽ có (ghép theo loại; Dùng được ghép theo số lượng)."""
    by_id = result["by_id"]
    site_types: dict[str, int] = {}
    for item in result["plan"]:
        if item["level"] == 1 and item["code"] not in ("VANCHUYEN", "KHOCANG"):
            site_types[item["code"]] = int(by_id[item["id"]].warehouse_type or 0)
    for site in result["new_sites"]:
        site_types[site["code"]] = site["warehouse_type"]
    have: dict[str, list[int]] = defaultdict(list)
    for (site_code, kind) in result["sub_target"].values():
        have[site_code].append(kind)
    out = []
    for site_code, wtype in sorted(site_types.items()):
        kinds = list(have.get(site_code, []))
        for name, kind in SUB_TEMPLATES.get(wtype, ()):
            if int(kind) in kinds:
                kinds.remove(int(kind))
                continue
            out.append({"site": site_code, "name": name, "kind": KIND_LABEL[int(kind)]})
        if wtype not in SUB_TEMPLATES:
            out.append({"site": site_code, "name": "(chưa có loại địa điểm: chọn loại rồi mới tạo mẫu)", "kind": ""})
    return out


def wrong_condition_rows(db, result: dict) -> list[dict]:
    """Dòng tồn có tình trạng khác tình trạng loại kho con sẽ ghi (C3): cần phiếu chuyển nội bộ."""
    from app.modules.stock.warehouse_tree import derive_condition

    out = []
    targets = result["sub_target"]
    for b in db.query(StockBalance).filter(StockBalance.qty != 0, StockBalance.warehouse_id.in_(list(targets) or [0])):
        _, kind = targets[b.warehouse_id]
        want = derive_condition(kind, b.condition)
        if want is not None and int(want) != int(b.condition):
            out.append({"warehouse": result["by_id"][b.warehouse_id].code, "product": b.product_code,
                        "condition": StockCondition(int(b.condition)).name, "want": StockCondition(int(want)).name,
                        "qty": Decimal(str(b.qty)), "action": "Phiếu chuyển nội bộ sang kho con Lỗi / Chờ kiểm cùng kho vật lý"})
    return out


def moves_up(db, result: dict) -> list[dict]:
    targets = result["sub_target"]
    out = []
    for lv in db.query(StockLevel).filter(StockLevel.warehouse_id.in_(list(targets) or [0])):
        out.append({"what": "Mức tối thiểu", "from": result["by_id"][lv.warehouse_id].code, "to": targets[lv.warehouse_id][0],
                    "detail": f"{lv.product_code}: {lv.min_qty}"})
    for kp in db.query(WarehouseKeeper).filter(WarehouseKeeper.warehouse_id.in_(list(targets) or [0])):
        out.append({"what": "Gán thủ kho", "from": result["by_id"][kp.warehouse_id].code, "to": targets[kp.warehouse_id][0],
                    "detail": f"tài khoản {kp.user_id}"})
    return out


def item_group_hints(db, result: dict) -> list[dict]:
    """Kho con nhận phân loại hàng nào, theo ĐMH cũ (mã kho của dòng ĐMH × phân loại của mã)."""
    from app.modules.product.model import Product
    from app.modules.purchase_order.model import POItem

    codes = {result["by_id"][wid].code: wid for wid in result["sub_target"]}
    if not codes:
        return []
    rows = (db.query(POItem.warehouse_code, ItemGroup.name).join(Product, Product.code == POItem.product_code)
            .join(ItemGroup, ItemGroup.id == Product.item_group_id).filter(POItem.warehouse_code.in_(list(codes)))
            .distinct().all())
    grouped: dict[str, list[str]] = defaultdict(list)
    for wcode, group in rows:
        grouped[wcode].append(group)
    return [{"sub": wcode, "groups": ", ".join(sorted(groups))} for wcode, groups in sorted(grouped.items())]


def _print_table(title: str, rows: list[dict], columns: list[str]) -> None:
    print(f"\n## {title} ({len(rows)} dòng)\n")
    if not rows:
        print("(không có)")
        return
    print(" | ".join(columns))
    for row in rows:
        print(" | ".join(str(row.get(c, "")) for c in columns))


def main() -> None:
    parser = argparse.ArgumentParser(description="In bảng xếp loại kho sang mô hình ba cấp (chỉ đọc).")
    parser.add_argument("--csv", help="Ghi thêm phần 1 ra tệp CSV (UTF-8 có BOM, mở bằng Excel)")
    args = parser.parse_args()
    db = SessionLocal()
    try:
        if db.query(Warehouse).filter(Warehouse.code == "KHOTONG").first() is None:
            sys.exit("Chưa có KHOTONG: chạy migration stock815 trước")
        result = classify(db)
        cols = ["id", "code", "name", "old", "used", "level", "parent", "kind", "company_id", "action"]
        _print_table("1. Mọi dòng kho", result["plan"], cols)
        _print_table("1b. Kho vật lý mới phải tạo", result["new_sites"], ["code", "name", "warehouse_type", "from"])
        _print_table("2. Kho con theo mẫu còn thiếu", missing_template_subs(result), ["site", "name", "kind"])
        _print_table("3. Dòng tồn ngược loại kho con", wrong_condition_rows(db, result),
                     ["warehouse", "product", "condition", "want", "qty", "action"])
        _print_table("4. Dời lên kho vật lý", moves_up(db, result), ["what", "from", "to", "detail"])
        _print_table("5. Phân loại hàng kho con nhận (gợi ý từ ĐMH)", item_group_hints(db, result), ["sub", "groups"])
        if args.csv:
            with open(args.csv, "w", encoding="utf-8-sig", newline="") as fh:
                writer = csv.DictWriter(fh, fieldnames=cols)
                writer.writeheader()
                writer.writerows(result["plan"])
            print(f"\nĐã ghi {args.csv}")
        print("\nCHỈ IN, CHƯA GHI GÌ. Duyệt bảng rồi mới làm bước ghi.")
    finally:
        db.rollback()
        db.close()


if __name__ == "__main__":
    main()
