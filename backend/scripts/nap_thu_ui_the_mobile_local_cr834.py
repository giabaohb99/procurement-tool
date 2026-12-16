"""Nạp THỬ GIAO DIỆN THẺ (điện thoại) và BẢNG (máy tính) của phần Sản phẩm trên DB LOCAL (duoc-CR-835). KHÔNG phải dữ liệu thật.

    # xem trước (chỉ đọc)
    docker compose exec -T -w /app -e PYTHONPATH=/app api python -m scripts.nap_thu_ui_the_mobile_local_cr834 --dry-run
    # ghi: cần đủ ba cờ chặn đích (lần đầu bị từ chối thì câu từ chối in mã máy để gõ lại ở --xac-nhan-may) + sao lưu tự động
    docker compose exec -T -w /app -e PYTHONPATH=/app -e P7_LOCAL_DB_HOSTNAME=<@@hostname của db> api python -m scripts.nap_thu_ui_the_mobile_local_cr834 \\
        --cho-ghi-local --xac-nhan-db procurement --xac-nhan-may <@@server_uuid> --thu-muc-sao-luu /tmp/p8-sao-luu [--da-sao-luu <tệp>]
    # thêm --xoa-lo để dọn đúng lô này; --chi-kiem để chỉ gọi API kiểm các tab (không ghi)

Đi qua API nghiệp vụ thật. Mã mang nhãn `THUUI2-`, ghi chú mang `[THU UI 2]`, kho vật lý `UIT2*`; không đụng lô cũ (`THUUI-*`, `THU825_*`, `NV*`, `ZZ-*`). Chạy lại không đẻ trùng.
"""
import argparse
import sys

from scripts.nap_thu_dinh_muc_bao_bi_local_cr825 import _guard_and_backup

from .nap_thu_ui_the_mobile_local_cr834_chung import Ctx2
from .nap_thu_ui_the_mobile_local_cr834_dinh_muc import run_boms
from .nap_thu_ui_the_mobile_local_cr834_don_mua import run_orders, run_sites
from .nap_thu_ui_the_mobile_local_cr834_kiem import check_tabs
from .nap_thu_ui_the_mobile_local_cr834_ma_ncc import run_pairs
from .nap_thu_ui_the_mobile_local_cr834_phap_ly import run_legal
from .nap_thu_ui_the_mobile_local_cr834_phieu_kho import run_stock_docs
from .nap_thu_ui_the_mobile_local_cr834_san_pham import run_history, run_products
from .nap_thu_ui_the_mobile_local_cr834_xoa_lo import delete_batch


def parse(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--dry-run", action="store_true", help="chỉ in việc sẽ làm, không ghi")
    ap.add_argument("--xoa-lo", action="store_true")
    ap.add_argument("--chi-kiem", action="store_true")
    ap.add_argument("--cho-ghi-local", action="store_true")
    ap.add_argument("--xac-nhan-db", default="")
    ap.add_argument("--xac-nhan-may", default="")
    ap.add_argument("--thu-muc-sao-luu", default="/tmp/p8-sao-luu")
    ap.add_argument("--da-sao-luu", default=None)
    return ap.parse_args(argv)


def load_all(ctx: Ctx2) -> None:
    """Thứ tự phụ thuộc: mã -> kho -> ĐMH và nhận hàng -> phiếu kho -> mã nhà cung cấp -> định mức -> pháp lý -> lịch sử sửa."""
    run_products(ctx)
    run_sites(ctx)
    run_orders(ctx)
    run_stock_docs(ctx)
    run_pairs(ctx)
    run_boms(ctx)
    run_legal(ctx)
    run_history(ctx)


def main(argv: list[str] | None = None) -> int:
    args = parse(argv)
    from app.core.database import SessionLocal
    from app.modules.production_data_loader.source_rows import SourceError

    if args.dry_run:
        with SessionLocal() as db:
            load_all(Ctx2(db, dry=True))
        return 0
    try:
        _guard_and_backup(args)
    except SourceError as exc:
        print(exc)
        return 2
    with SessionLocal() as db:
        ctx = Ctx2(db)
        if args.xoa_lo:
            delete_batch(ctx)
            return 0
        if not args.chi_kiem:
            load_all(ctx)
        bad = check_tabs(ctx)
        ctx.say("Mọi tab kỳ vọng đều có dữ liệu, danh sách phân trang đủ." if bad == 0 else f"{bad} ô kỳ vọng rỗng hoặc lỗi.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
