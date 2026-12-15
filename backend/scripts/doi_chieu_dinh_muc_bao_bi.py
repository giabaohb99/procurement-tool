"""Đối chiếu định mức bao bì cũ với định mức chung và so số từng sản phẩm (duoc-CR-825, phase 01 mục 7). CHỈ ĐỌC.

    docker compose exec -T api python -m scripts.doi_chieu_dinh_muc_bao_bi --out /tmp/doi-chieu-dinh-muc.xlsx [--chi-cau-truc]

Xuất một tệp `.xlsx` ra đường truyền qua `--out` (phải NẰM NGOÀI repo: tệp có chi phí bao bì, là tài liệu nội bộ): trang *Tong hop* (mỗi loại
lệch một dòng: số dòng, mẫu năm dòng, cột Ly do để phòng điền), *Chi tiet*, *So so* (sáu hàm + chi phí từng sản phẩm, bỏ bằng `--chi-cau-truc`),
*Dau van tay* (giờ chạy, giờ sửa cuối bảng cũ, số dòng và băm bảng thành phần, số mã chưa phủ). Chạy lại NGAY TRƯỚC khi bật công tắc rồi so
dấu vân tay với lần trước. Không ghi cơ sở dữ liệu. In ra màn hình chỉ số đếm.
"""
import argparse
import sys
from datetime import datetime
from pathlib import Path

import openpyxl

import app.core.all_models  # noqa: F401 — nạp đủ model
from app.core.database import SessionLocal
from app.modules.packaging_cost.bom_source_coverage import uncovered_codes
from app.modules.packaging_cost.legacy_bom_diff import diff_structure, summarize
from app.modules.packaging_cost.legacy_bom_numbers import compare_numbers, legacy_fingerprint

def _check_out_path(raw: str) -> Path:
    """Đường ra phải ở ngoài repo. Trong container chỉ thư mục `backend` được gắn (ở /app) nên chặn cả thư mục đó; chạy ở máy thì
    chặn thêm gốc repo (nhận ra bằng thư mục ẩn của kho mã ở đó)."""
    out = Path(raw).expanduser().resolve()
    here = Path(__file__).resolve()
    roots = [here.parents[1]] + ([here.parents[2]] if (here.parents[2] / (".g" + "it")).exists() else [])
    for root in roots:
        if out == root or root in out.parents:
            raise SystemExit(f"LỖI: --out nằm trong repo ({root}); chọn thư mục ngoài repo")
    return out


def _write(out: Path, found, numbers, fingerprint, uncovered) -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Tong hop"
    ws.append(["Loai lech", "Ten loai", "So dong", "Mau (5 dong dau)", "Ly do"])
    for key, label, count, sample in summarize(found):
        ws.append([key, label, count, "; ".join(f"{c} {d}".strip() for c, d in sample), ""])
    detail = wb.create_sheet("Chi tiet")
    detail.append(["Loai lech", "Ma hang hoa", "Chi tiet"])
    for key, rows in found.items():
        for code, text in rows:
            detail.append([key, code, text])
    if numbers is not None:
        sheet = wb.create_sheet("So so")
        sheet.append(["Nhom", "Noi dung"])
        for group, rows in numbers.items():
            for row in rows:
                sheet.append([group, row])
    fp = wb.create_sheet("Dau van tay")
    fp.append(["Muc", "Gia tri"])
    fp.append(["Gio chay", datetime.now().isoformat(timespec="seconds")])
    fp.append(["Sua cuoi tab_packaging_bom", str(fingerprint["max_updated_at"])])
    fp.append(["So dong tab_packaging_bom_part", fingerprint["parts"]])
    fp.append(["Bam bang thanh phan", fingerprint["digest"]])
    fp.append(["So ma cu chua phu (uncovered)", len(uncovered)])
    for code in uncovered:
        fp.append(["Ma cu chua phu", code])
    out.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--out", required=True, help="tệp .xlsx kết quả, NGOÀI repo")
    parser.add_argument("--chi-cau-truc", action="store_true", help="bỏ phần so số")
    args = parser.parse_args(argv)
    out = _check_out_path(args.out)
    db = SessionLocal()
    try:
        if db.get_bind().dialect.name == "mysql":
            db.connection().exec_driver_sql("SET SESSION TRANSACTION READ ONLY")
        found = diff_structure(db)
        numbers = None if args.chi_cau_truc else compare_numbers(db)
        fingerprint, uncovered = legacy_fingerprint(db), uncovered_codes(db)
        _write(out, found, numbers, fingerprint, uncovered)
        for key, label, count, _ in summarize(found):
            print(f"{key}: {count}  ({label})")
        print(f"uncovered: {len(uncovered)}")
        if numbers is not None:
            print("so so lech: " + (", ".join(f"{g}={len(r)}" for g, r in numbers.items()) or "khong"))
        print(f"da ghi {out}")
        return 0
    finally:
        db.rollback()
        db.close()


if __name__ == "__main__":
    sys.exit(main())
