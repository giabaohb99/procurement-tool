"""Nạp bảng mã DEGO ↔ mã NCC gia công từ sheet "Data đồng bộ NCC GC" của DRIVE ĐẦU VÀO SX (QLSX đợt đầu, kế hoạch 261128 P1).

Mọi dòng nạp vào ở trạng thái CHƯA CHỐT; QLDL soát rồi bấm Chốt trên màn (câu 11, chốt 30/11/2026). Tệp nguồn có dữ liệu nội bộ
nên KHÔNG để trong repo — truyền đường dẫn vào, chạy với thư mục tệp mount chỉ-đọc:

    docker compose run --rm --no-deps -T -v "<thư mục tệp>:/nguon:ro" --entrypoint python api \\
        scripts/nap_ma_ncc_gia_cong.py "/nguon/DRIVE ĐẦU VÀO SX 11.09.2026 (chốt).xlsx"            # chạy thử
    ... --apply                                                                                     # ghi thật

Luật:
- Cột: Mã của DEGO · Tên của DEGO · Mã của NCC · Tên của NCC · NCC GC · Phân loại (dòng tiêu đề thứ 3, dữ liệu từ dòng 4).
- NCC GC khớp danh mục NCC theo mã hoặc tên, không phân biệt hoa thường / dấu ("HÀ LONG" → mã "Hà Long").
- Mã DEGO phải có trong danh mục mã hàng (so không phân biệt hoa thường: `nhg0713.1` = `NHG0713.1`); không có thì bỏ qua và
  liệt kê.
- Cùng (NCC, mã NCC) trỏ sang NHIỀU mã DEGO = một BỘ (Hà Long: mã `CHIDA…` = chai + nắp): mỗi mã DEGO một dòng, số lượng 1,
  ghi chú "Bộ gồm n mã DEGO". Dòng trùng y (cùng mã DEGO) giữ một.
- Dòng đã có trên ERP (cùng NCC, mã NCC, mã DEGO) thì để yên (chạy lại bao nhiêu lần cũng được).
"""
import sys
import unicodedata
from collections import defaultdict

sys.path.insert(0, ".")

import openpyxl  # noqa: E402

from app.core import all_models  # noqa: F401,E402
from app.core.database import SessionLocal  # noqa: E402
from app.core.item_master_codes import ItemKind, SupplierItemMapStatus  # noqa: E402
from app.modules.item_master.model import ItemCodeType, SupplierItemMap  # noqa: E402
from app.modules.product.model import Product  # noqa: E402
from app.modules.supplier.model import Supplier  # noqa: E402

SHEET = "Data đồng bộ NCC GC"
KIND_BY_LABEL = {"VTBB": ItemKind.PACKAGING}


def fold(s) -> str:
    s = unicodedata.normalize("NFD", str(s or "").strip().lower()).replace("đ", "d")
    return " ".join("".join(c for c in s if unicodedata.category(c) != "Mn").split())


def cell(row, i) -> str:
    return str(row[i]).strip() if i < len(row) and row[i] is not None else ""


def main(path: str, apply: bool) -> None:
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    rows = [r for r in wb[SHEET].iter_rows(min_row=4, values_only=True) if r and any(r[:4])]
    db = SessionLocal()
    try:
        suppliers = {}
        for code, name in db.query(Supplier.code, Supplier.name).all():
            suppliers.setdefault(fold(code), code)
            suppliers.setdefault(fold(name), code)
        kind_of = dict(db.query(Product.code, ItemCodeType.item_kind)
                       .outerjoin(ItemCodeType, ItemCodeType.id == Product.code_type_id).all())
        canonical = {c.upper(): c for c in kind_of}      # mã DEGO đúng chữ hoa / thường như trong danh mục
        existing = set(db.query(SupplierItemMap.supplier_code, SupplierItemMap.supplier_item_code,
                                SupplierItemMap.product_code).all())

        groups: dict[tuple, list] = defaultdict(list)
        skipped_blank, unknown_supplier, missing_product = 0, set(), []
        for r in rows:
            dego, dego_name, ncc_code, ncc_name, ncc_gc, label = (cell(r, i) for i in range(6))
            if not dego or not ncc_code:
                skipped_blank += 1
                continue
            sup = suppliers.get(fold(ncc_gc))
            if not sup:
                unknown_supplier.add(ncc_gc)
                continue
            groups[(sup, ncc_code)].append((dego, ncc_name, label))

        to_add, dup_same, already, kits = [], 0, 0, []
        for (sup, ncc_code), items in groups.items():
            by_dego: dict[str, tuple] = {}
            for dego, ncc_name, label in items:
                if dego.upper() in {d.upper() for d in by_dego}:
                    dup_same += 1
                    continue
                by_dego[dego] = (ncc_name, label)
            if len(by_dego) > 1:
                kits.append(f"{sup} / {ncc_code} = " + " + ".join(sorted(by_dego)))
            for dego, (ncc_name, label) in by_dego.items():
                real = canonical.get(dego.upper())
                if real is None:
                    missing_product.append(dego)
                    continue
                if (sup, ncc_code, real) in existing:
                    already += 1
                    continue
                kind = int(KIND_BY_LABEL.get(label.upper(), kind_of.get(real) or 0))
                note = f"Nạp từ Data đồng bộ NCC GC; bộ gồm {len(by_dego)} mã DEGO" if len(by_dego) > 1                     else "Nạp từ Data đồng bộ NCC GC"
                to_add.append(SupplierItemMap(supplier_code=sup, supplier_item_code=ncc_code[:50],
                                              supplier_item_name=ncc_name[:255], product_code=real, qty_per_unit=1,
                                              item_kind=kind, status=int(SupplierItemMapStatus.DRAFT), note=note))

        db.add_all(to_add)
        print(f"Dòng đọc được: {len(rows)} · thiếu mã DEGO / mã NCC: {skipped_blank}")
        print(f"Sẽ thêm: {len(to_add)} dòng (Chưa chốt) · đã có trên ERP: {already} · dòng trùng y bỏ bớt: {dup_same}")
        print(f"NCC không có trong danh mục: {sorted(unknown_supplier) or 'không'}")
        print(f"Mã DEGO chưa có trong danh mục mã hàng ({len(missing_product)}): {missing_product[:30]}")
        print(f"Mã NCC là BỘ nhiều mã DEGO ({len(kits)}), ví dụ: {kits[:5]}")
        if apply:
            db.commit()
            print("ĐÃ GHI.")
        else:
            db.rollback()
            print("Chạy thử, chưa ghi gì. Thêm --apply để ghi.")
    finally:
        db.close()


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--apply"]
    if not args:
        sys.exit("Thiếu đường dẫn tệp DRIVE ĐẦU VÀO SX (.xlsx)")
    main(args[0], "--apply" in sys.argv)
