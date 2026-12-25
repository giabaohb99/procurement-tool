"""Nạp tồn ban đầu vào sổ kho sản xuất từ tệp sổ vật tư bao bì của phòng Sản xuất (bao-CR-810).

Đọc hai sheet của tệp *XUẤT NHẬP TỒN - VTBB*: **DATA MỚI** (danh mục kho: tên viết tắt, mã kho bên kế toán, định nghĩa) và
**TỒN KHO** (mỗi dòng một kho + thương hiệu + mã; lấy cột *Tồn (có thể SX)* làm tồn dùng được, *Tồn (Lỗi)* làm tồn lỗi, *Ngày
nhập cuối* làm ngày hàng về để tính tuổi tồn). Ra phiếu NHÁP loại *Nhập tồn ban đầu*, mỗi kho + công ty một phiếu; không tự xác
nhận. Luật đầy đủ ở `app/modules/stock/opening_import.py` và tệp 07 của thiết kế Kho.

Chạy TRONG container api. Mặc định CHẠY THỬ (không ghi gì); `--apply` mới ghi:
    docker cp "<tệp>.xlsx" procurement-tool-api-1:/tmp/vtbb.xlsx
    docker compose exec -T api python -m scripts.import_stock_opening /tmp/vtbb.xlsx --default-company DEGO \\
        --brand-company DEGO=DEGO --brand-company IDA=IDA --alias "KHO C1-2 Long Thịnh=Kho C1-2" --prepare --report /tmp/ton.tsv \\
        --recount /tmp/kiem_ke_lai.tsv
    ... thêm --apply để ghi

Cột *Đơn vị* (tùy chọn): số theo đơn vị khác đơn vị tồn thì đổi theo hệ số chung hoặc quy cách đã có; số âm hoặc 0 không nạp mà
số âm không nạp mà ra danh sách số âm cần kiểm kê lại (`--recount`); số 0 bỏ qua, chỉ đếm. Chạy thử in BỐN SỐ cộng đúng tổng
dòng tồn của tệp: nạp được, không nạp vì đơn vị, số âm cần kiểm kê lại, bỏ qua vì số 0 (thêm dòng không nạp vì lý do khác nếu có).

`--prepare`: bù danh mục kho theo sheet DATA MỚI (mã kho kế toán, loại kho) và bật sổ kho sản xuất cho các kho có dòng tồn.
Không tạo kho con theo loại hàng: tên kho nhà máy chia theo loại hàng (`VTBB_DEGO`, `XL_VTBB_DEGO`...) chưa có trên ERP thì
trỏ về kho *Dego Cần Thơ*, dòng tồn vào ngăn Dùng được (hay ngăn Lỗi) của kho vật lý đó. Tệp nguồn có dữ liệu thật: để NGOÀI repo. Trên bản đang chạy thật phải được chủ dự án duyệt.
"""
import argparse
import sys
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

import openpyxl

import app.core.all_models  # noqa: F401 — nạp đủ model để SQLAlchemy dựng được mapper
from app.core.database import SessionLocal
from app.core.product_codes import StockCondition
from app.modules.company.model import Company
from app.modules.stock.opening_import import (LevelRow, OpeningRow, apply_levels, apply_opening, factory_aliases, plan_opening,
                                              prepare_warehouses)

CATALOG_SHEET = "DATA MỚI"
STOCK_SHEET = "TỒN KHO"
HEADER_SCAN_ROWS = 12
MAX_EXACT_NUMBER = 10 ** 15          # Excel giữ đúng tới 15 chữ số


def _cells(row) -> list:
    return list(row)


def _text(value) -> str:
    return str(value).strip() if value is not None else ""


def _number(value) -> Decimal:
    if value in (None, ""):
        return Decimal("0")
    try:
        return Decimal(str(value)).quantize(Decimal("0.001"))
    except InvalidOperation:
        return Decimal("0")


def _serial_cell(value) -> tuple[str, str]:
    """Ô *Số seri*: (chữ, lý do không đọc được). Excel chỉ giữ 15 chữ số ở ô dạng số: seri dài hơn đã mất số, không cứu được.
    Ô số nguyên mà tệp ghi 24001.0 (xuất từ Google Sheets) thì bỏ phần .0; ô dạng chữ giữ nguyên, kể cả số 0 ở đầu."""
    if isinstance(value, (int, float)) and not isinstance(value, bool) and abs(value) >= MAX_EXACT_NUMBER:
        return "", "số seri để dạng số nên Excel đã làm mất chữ số: đổi cột Số seri sang dạng chữ rồi nạp lại"
    if isinstance(value, float) and value.is_integer():
        return str(int(value)), ""
    return _text(value), ""


def _date(value) -> date | None:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return None


def read_catalog(wb) -> list[tuple[str, str, str]]:
    """Sheet DATA MỚI: khối danh mục kho có ba cột *Tên kho - Viết tắt*, *Mã Kho*, *Định nghĩa*."""
    ws = wb[CATALOG_SHEET]
    out, cols = [], None
    for index, row in enumerate(ws.iter_rows(values_only=True)):
        cells = [_text(v) for v in row]
        if cols is None:
            if index >= HEADER_SCAN_ROWS:
                raise SystemExit(f"Không thấy cột *Tên kho - Viết tắt* trong sheet {CATALOG_SHEET}")
            if "Tên kho - Viết tắt" in cells and "Mã Kho" in cells and "Định nghĩa" in cells:
                cols = (cells.index("Tên kho - Viết tắt"), cells.index("Mã Kho"), cells.index("Định nghĩa"))
            continue
        abbr = cells[cols[0]] if cols[0] < len(cells) else ""
        if abbr:
            out.append((abbr, cells[cols[1]] if cols[1] < len(cells) else "", cells[cols[2]] if cols[2] < len(cells) else ""))
    return out


def read_stock(wb) -> list[OpeningRow]:
    """Sheet TỒN KHO: dòng tiêu đề có *Mã VTBB Nội Bộ*; dòng tiêu đề phụ ngay dưới có *Tồn (có thể SX)*, *Tồn (Lỗi)*."""
    ws = wb[STOCK_SHEET]
    rows = list(ws.iter_rows(values_only=True))
    head = next((i for i, r in enumerate(rows[:HEADER_SCAN_ROWS])
                 if "Mã VTBB Nội Bộ" in [_text(v) for v in r] and "Thương hiệu" in [_text(v) for v in r]), None)
    if head is None:
        raise SystemExit(f"Không thấy dòng tiêu đề *Mã VTBB Nội Bộ* trong sheet {STOCK_SHEET}")
    header, sub = [_text(v) for v in rows[head]], [_text(v) for v in rows[head + 1]]
    try:
        c_wh = next(i for i, v in enumerate(header) if v.startswith("Tên kho"))
        c_brand, c_code = header.index("Thương hiệu"), header.index("Mã VTBB Nội Bộ")
        c_ok, c_bad = sub.index("Tồn (có thể SX)"), sub.index("Tồn (Lỗi)")
    except (StopIteration, ValueError):
        raise SystemExit(f"Sheet {STOCK_SHEET} thiếu cột tên kho, thương hiệu, mã, tồn có thể sản xuất hoặc tồn lỗi") from None
    c_last_in = header.index("Ngày nhập cuối") if "Ngày nhập cuối" in header else None
    c_min = next((i for i, v in enumerate(header) if v.startswith("Min")), None)
    c_moq = next((i for i, v in enumerate(header) if v.startswith("MOQ")), None)
    #  Ba cột lô của mẫu B (thiết kế lô 08 mục 3.7), có thì đọc; tệp của phòng chưa có thì nạp không lô như cũ.
    c_lot, c_mfg, c_exp = (header.index(name) if name in header else None for name in ("Số lô", "Ngày sản xuất", "Hạn dùng"))
    c_serial = header.index("Số seri") if "Số seri" in header else None
    #  Việc C (A1 chốt 25/12): cột *Đơn vị* tùy chọn; trống là số theo đơn vị tồn của mã.
    c_unit = header.index("Đơn vị") if "Đơn vị" in header else None
    out = []
    for offset, row in enumerate(rows[head + 2:], start=head + 3):
        cells = _cells(row)
        code = _text(cells[c_code]) if c_code < len(cells) else ""
        if not code or code == "Mã VTBB Nội Bộ":
            continue
        warehouse, brand = _text(cells[c_wh]), _text(cells[c_brand])
        brand = "" if brand.startswith("#") else brand          # ô lỗi công thức (#N/A) coi như trống
        aged = _date(cells[c_last_in]) if c_last_in is not None and c_last_in < len(cells) else None
        lot = {"lot_no": _text(cells[c_lot]) if c_lot is not None and c_lot < len(cells) else "",
               "mfg_date": _date(cells[c_mfg]) if c_mfg is not None and c_mfg < len(cells) else None,
               "exp_date": _date(cells[c_exp]) if c_exp is not None and c_exp < len(cells) else None}
        serial_text, serial_error = _serial_cell(cells[c_serial]) if c_serial is not None and c_serial < len(cells) else ("", "")
        unit = _text(cells[c_unit]) if c_unit is not None and c_unit < len(cells) else ""
        written = False
        for col, condition in ((c_ok, StockCondition.NORMAL), (c_bad, StockCondition.DEFECT)):
            qty = _number(cells[col]) if col < len(cells) else Decimal("0")
            if qty != 0:
                written = True
                out.append(OpeningRow(f"{STOCK_SHEET} dòng {offset}", warehouse, brand, code, qty, int(condition), aged,
                                      serial_text=serial_text, serial_error=serial_error, unit=unit, **lot))
                serial_text = ""      # dòng có cả tồn tốt và tồn lỗi: seri tính cho phần ghi trước, không ghi hai lần
        if not written:
            #  Việc C (A1 chốt 25/12): dòng có mã mà cả hai cột tồn bằng 0 vẫn đưa vào để đếm *bỏ qua vì số 0*.
            out.append(OpeningRow(f"{STOCK_SHEET} dòng {offset}", warehouse, brand, code, Decimal("0"),
                                  int(StockCondition.NORMAL), aged, unit=unit, **lot))
        if c_min is not None and c_min < len(cells) and _number(cells[c_min]) > 0:
            LEVEL_ROWS.append(LevelRow(f"{STOCK_SHEET} dòng {offset}", warehouse, brand, code, _number(cells[c_min]),
                                       _number(cells[c_moq]) if c_moq is not None and c_moq < len(cells) else Decimal("0")))
    return out


LEVEL_ROWS: list = []     # mức tối thiểu đọc cùng lượt với tồn (cột Min, MOQ của sheet TỒN KHO)


def _pairs(values: list[str], label: str) -> dict[str, str]:
    out = {}
    for item in values or []:
        if "=" not in item:
            raise SystemExit(f"{label} phải có dạng A=B: {item}")
        left, right = item.split("=", 1)
        out[left.strip()] = right.strip()
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source", help="tệp sổ vật tư bao bì (.xlsx)")
    ap.add_argument("--as-of", default="", help="ngày chốt tồn ban đầu, dạng năm-tháng-ngày (mặc định hôm nay)")
    ap.add_argument("--default-company", default="", help="mã công ty mặc định của tệp")
    ap.add_argument("--brand-company", action="append", default=[], help="mã thương hiệu=mã công ty, lặp được")
    ap.add_argument("--alias", action="append", default=[], help="tên kho trên tệp=tên hoặc mã kho trên ERP, lặp được")
    ap.add_argument("--prepare", action="store_true", help="bù danh mục kho và bật sổ kho sản xuất cho kho có tồn")
    ap.add_argument("--no-price", action="store_true", help="không gợi ý giá từ đơn mua hàng")
    ap.add_argument("--report", default="", help="ghi dòng không nạp được ra tệp TSV")
    ap.add_argument("--recount", default="", help="ghi dòng số âm (cần kiểm kê lại) ra tệp TSV, kèm số trên tệp")
    ap.add_argument("--levels", action="store_true", help="nạp mức tồn tối thiểu và lượng đặt tối thiểu (cột Min, MOQ)")
    ap.add_argument("--only-levels", action="store_true", help="chỉ nạp mức tối thiểu, không đụng phiếu tồn ban đầu")
    ap.add_argument("--apply", action="store_true", help="ghi thật (mặc định chỉ chạy thử)")
    args = ap.parse_args()

    as_of = date.fromisoformat(args.as_of) if args.as_of else date.today()
    aliases = _pairs(args.alias, "--alias")
    wb = openpyxl.load_workbook(args.source, read_only=True, data_only=True)
    catalog, rows = read_catalog(wb), read_stock(wb)

    db = SessionLocal()
    try:
        companies = {c.code.strip().upper(): c.id for c in db.query(Company).all() if c.code}

        def company_id(code: str) -> int:
            cid = companies.get(code.strip().upper())
            if cid is None:
                raise SystemExit(f"Không có công ty mã {code}")
            return cid

        default_company = company_id(args.default_company) if args.default_company else None
        brand_companies = {k: company_id(v) for k, v in _pairs(args.brand_company, "--brand-company").items()}
        #  Kho nhà máy chia theo loại hàng trên tệp (VTBB_DEGO...) không tạo lại: trỏ về kho vật lý nhà máy (đối chiếu vòng 2 C1).
        aliases = factory_aliases(db, catalog, aliases)
        print("GHI THẬT" if args.apply else "CHẠY THỬ (không ghi)")
        print(f"  Danh mục kho trên tệp: {len(catalog)} dòng; dòng tồn: {len(rows)}; ngày chốt: {as_of:%d/%m/%Y}")
        if args.prepare:
            report = prepare_warehouses(db, catalog, {r.warehouse for r in rows if r.qty != 0}, aliases=aliases)
            for key, value in report.items():
                print(f"  Kho, {key}: {value}")
        plan = plan_opening(db, rows, default_company_id=default_company, aliases=aliases, brand_companies=brand_companies,
                            suggest_price=not args.no_price)
        for key, value in plan.summary().items():
            print(f"  {key}: {value}")
        #  Việc C: các con số chủ dự án cần đọc trước khi ghi thật; cộng lại bằng tổng dòng tồn đọc được (A1 chốt 25/12).
        other = len(plan.errors) - plan.unit_errors
        print(f"  BỐN SỐ: nạp được {sum(len(v) for v in plan.docs.values())} · không nạp vì đơn vị {plan.unit_errors} · "
              f"số âm cần kiểm kê lại {len(plan.recount)} · bỏ qua vì số 0 {plan.zero_rows}"
              + (f" · (thêm: không nạp vì lý do khác {other})" if other else "") + f" · tổng {len(rows)} dòng")
        reasons: dict[str, int] = {}
        for _, reason in plan.errors:
            short = reason.split("\"")[0].split(" mã ")[0]
            reasons[short] = reasons.get(short, 0) + 1
        if reasons:
            print("  Lý do không nạp:", reasons)
        if args.report:
            with open(args.report, "w", encoding="utf-8") as f:
                f.write("chỗ trong tệp\tlý do\n")
                for source, reason in plan.errors:
                    f.write(f"{source}\t{reason}\n")
            print(f"  Danh sách dòng không nạp: {args.report}")
        if args.recount:
            with open(args.recount, "w", encoding="utf-8") as f:
                f.write("chỗ trong tệp\tkho\tthương hiệu\tmã\tsố trên tệp\tđơn vị trên tệp\ttình trạng\n")
                for r in plan.recount:
                    state = "lỗi" if r.condition == int(StockCondition.DEFECT) else "dùng được"
                    f.write(f"{r.source}\t{r.warehouse}\t{r.brand}\t{r.product_code}\t{r.qty.normalize():f}\t{r.unit}\t{state}\n")
            print(f"  Danh sách số âm cần kiểm kê lại: {args.recount}")
        if args.only_levels:
            args.levels = True
        if args.levels:
            level_result = apply_levels(db, LEVEL_ROWS, aliases=aliases)
            print(f"  Mức tồn tối thiểu: tạo {level_result['tạo']}, cập nhật {level_result['cập nhật']}, "
                  f"bỏ qua {len(level_result['bỏ qua'])}")
        if args.apply:
            db.commit()      # phần bù danh mục kho, mức tối thiểu
            if args.only_levels:
                print("  Chỉ nạp mức tối thiểu: không đụng phiếu tồn ban đầu.")
                return 0
            result = apply_opening(db, plan, as_of=as_of, brand_companies=brand_companies)
            print("  Kết quả:", {k: v for k, v in result.items() if k != "số phiếu"})
            print("  Số tạm các phiếu nháp:", ", ".join(result["số phiếu"]))
        else:
            db.rollback()
    finally:
        db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
