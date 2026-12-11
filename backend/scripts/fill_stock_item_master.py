"""Bù danh mục sản phẩm từ tệp sổ vật tư bao bì của phòng Sản xuất, trước khi nạp tồn ban đầu của Kho (bao-CR-810).

Việc làm: (1) điền đơn vị tính cho mã ERP đang TRỐNG đơn vị, lấy từ sheet KHAI BÁO VTBB; (2) khai các mã đang có dòng tồn trên
sheet TỒN KHO mà ERP chưa có. Mã đã có đơn vị không bị đụng. Chi tiết luật ở `app/modules/stock/product_fill.py`.

Chạy TRONG container api. Mặc định là CHẠY THỬ (không ghi); chỉ ghi khi có --apply:
    docker cp "<tệp sổ vật tư>.xlsx" procurement-tool-api-1:/tmp/vtbb.xlsx
    docker compose exec -T api python -m scripts.fill_stock_item_master /tmp/vtbb.xlsx                  # chạy thử
    docker compose exec -T api python -m scripts.fill_stock_item_master /tmp/vtbb.xlsx --apply          # ghi thật
    ... --all-declared      # khai cả mã có trên sheet KHAI BÁO VTBB nhưng chưa có dòng tồn
    ... --report /tmp/bu.tsv  # ghi danh sách mã đã bù ra tệp để phòng soát

Tệp nguồn nằm NGOÀI repo (có dữ liệu thật của phòng). Chạy lại bao nhiêu lần cũng được: lần sau không còn gì để bù.
Trên bản đang chạy thật: phải được chủ dự án duyệt trước, vì ghi vào bảng sản phẩm dùng chung với Thu mua.
"""
import argparse
import sys

import openpyxl

import app.core.all_models  # noqa: F401 — nạp đủ model để SQLAlchemy dựng được mapper
from app.core.database import SessionLocal
from app.modules.stock.product_fill import SheetItem, apply_fill, plan_fill

DECLARE_SHEET = "KHAI BÁO VTBB"
STOCK_SHEET = "TỒN KHO"
HEADER_SCAN_ROWS = 12


def _cells(row) -> list[str]:
    return [str(v).strip() if v is not None else "" for v in row]


def read_declared_items(wb) -> dict[str, SheetItem]:
    """Sheet KHAI BÁO VTBB có ba khối danh mục cạnh nhau; mỗi khối có cột Mã VTBB, cột tên ngay sau, cột Đơn vị tính."""
    ws = wb[DECLARE_SHEET]
    items: dict[str, SheetItem] = {}
    blocks: list[tuple[int, int, int]] = []
    for index, row in enumerate(ws.iter_rows(values_only=True)):
        cells = _cells(row)
        if not blocks:
            if index >= HEADER_SCAN_ROWS:
                raise SystemExit(f"Không thấy dòng tiêu đề (Mã VTBB, Đơn vị tính) trong sheet {DECLARE_SHEET}")
            code_cols = [i for i, c in enumerate(cells) if c == "Mã VTBB"]
            unit_cols = [i for i, c in enumerate(cells) if c == "Đơn vị tính"]
            if code_cols and len(code_cols) == len(unit_cols):
                blocks = [(c, c + 1, u) for c, u in zip(code_cols, unit_cols)]
            continue
        for code_col, name_col, unit_col in blocks:
            code = cells[code_col] if code_col < len(cells) else ""
            if code and code not in items:
                items[code] = SheetItem(code, cells[name_col] if name_col < len(cells) else "",
                                        cells[unit_col] if unit_col < len(cells) else "")
    return items


def read_stock_items(wb) -> dict[str, SheetItem]:
    """Sheet TỒN KHO: mỗi dòng một dòng tồn; lấy mã, tên, đơn vị."""
    ws = wb[STOCK_SHEET]
    items: dict[str, SheetItem] = {}
    cols = None
    for index, row in enumerate(ws.iter_rows(values_only=True)):
        cells = _cells(row)
        if cols is None:
            if index >= HEADER_SCAN_ROWS:
                raise SystemExit(f"Không thấy dòng tiêu đề (Mã VTBB Nội Bộ) trong sheet {STOCK_SHEET}")
            if "Mã VTBB Nội Bộ" in cells and "Tên VTBB" in cells and "ĐVT" in cells:
                cols = (cells.index("Mã VTBB Nội Bộ"), cells.index("Tên VTBB"), cells.index("ĐVT"))
            continue
        code = cells[cols[0]] if cols[0] < len(cells) else ""
        if code and code != "Mã VTBB Nội Bộ" and code not in items:
            items[code] = SheetItem(code, cells[cols[1]] if cols[1] < len(cells) else "",
                                    cells[cols[2]] if cols[2] < len(cells) else "")
    return items


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source", help="tệp sổ vật tư bao bì (.xlsx)")
    ap.add_argument("--apply", action="store_true", help="ghi thật (mặc định chỉ chạy thử)")
    ap.add_argument("--all-declared", action="store_true", help="khai cả mã chưa có dòng tồn")
    ap.add_argument("--report", default="", help="ghi danh sách mã đã bù ra tệp TSV")
    args = ap.parse_args()

    wb = openpyxl.load_workbook(args.source, read_only=True, data_only=True)
    declared = read_declared_items(wb)
    in_stock = read_stock_items(wb)
    #  Sheet khai báo là nguồn chính của tên và đơn vị; mã chỉ có ở sheet tồn thì lấy tên, đơn vị ở sheet tồn.
    merged = dict(in_stock)
    merged.update(declared)
    create_codes = None if args.all_declared else set(in_stock)

    db = SessionLocal()
    try:
        plan = plan_fill(db, list(merged.values()), create_codes=create_codes)
        print("GHI THẬT" if args.apply else "CHẠY THỬ (không ghi)")
        print(f"  Mã trên sheet khai báo: {len(declared)}; mã có dòng tồn: {len(in_stock)}")
        for key, value in plan.summary().items():
            print(f"  {key}: {value}")
        if args.report:
            with open(args.report, "w", encoding="utf-8") as f:
                f.write("việc\tmã\ttên\tđơn vị\tnhóm hàng\n")
                for product, unit_name in plan.unit_updates:
                    f.write(f"điền đơn vị\t{product.code}\t{product.name}\t{unit_name}\t{product.item_group}\n")
                for v in plan.new_products:
                    f.write(f"khai mới\t{v['code']}\t{v['name']}\t{v['unit']}\t{v['item_group']}\n")
                for code in plan.skipped_codes:
                    f.write(f"bỏ qua\t{code}\t\t\t\n")
            print(f"  Danh sách chi tiết: {args.report}")
        if args.apply:
            apply_fill(db, plan)
            db.commit()
            print("Đã ghi.")
        else:
            db.rollback()
    finally:
        db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
