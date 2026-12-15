"""Nạp THỬ lịch sử mua hàng và tồn kho cho hai tab của chi tiết Sản phẩm trên DB LOCAL (duoc-CR-825). KHÔNG phải dữ liệu thật.

    docker compose exec -T -w /app -e PYTHONPATH=/app api python -m scripts.nap_thu_ui_mua_kho_local_cr825 --dry-run
    docker compose exec -T -w /app -e PYTHONPATH=/app -e P7_LOCAL_DB_HOSTNAME=<@@hostname của db> api python -m scripts.nap_thu_ui_mua_kho_local_cr825 \\
        --cho-ghi-local --xac-nhan-db procurement --xac-nhan-may <@@server_uuid> --thu-muc-sao-luu /tmp/p8-sao-luu [--da-sao-luu <tệp>]
    # thêm --xoa-lo để dọn đúng lô này; --chi-kiem để chỉ gọi API kiểm hai tab (không ghi)

Đi qua API nghiệp vụ thật (tạo kho, tạo / gửi / duyệt ĐMH, ghi lần nhận của thủ kho, lập và xác nhận phiếu kho). Chạy lại không đẻ trùng.
"""
import argparse
import sys

from scripts.nap_thu_dinh_muc_bao_bi_local_cr825 import _guard_and_backup

from .nap_thu_ui_mua_kho_local_cr825_chung import Ctx
from .nap_thu_ui_mua_kho_local_cr825_don_mua import run_orders
from .nap_thu_ui_mua_kho_local_cr825_kho import run_sites
from .nap_thu_ui_mua_kho_local_cr825_kho_phieu import run_stock_docs
from .nap_thu_ui_mua_kho_local_cr825_kiem import check_tabs
from .nap_thu_ui_mua_kho_local_cr825_xoa_lo import delete_batch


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


def load_all(ctx: Ctx) -> None:
    run_sites(ctx)
    run_orders(ctx)
    run_stock_docs(ctx)


def main(argv: list[str] | None = None) -> int:
    args = parse(argv)
    from app.core.database import SessionLocal
    from app.modules.production_data_loader.source_rows import SourceError

    if args.dry_run:
        with SessionLocal() as db:
            load_all(Ctx(db, dry=True))
        return 0
    try:
        _guard_and_backup(args)
    except SourceError as exc:
        print(exc)
        return 2
    with SessionLocal() as db:
        ctx = Ctx(db)
        if args.xoa_lo:
            delete_batch(ctx)
            return 0
        if not args.chi_kiem:
            load_all(ctx)
        bad = check_tabs(ctx)
        ctx.say("Hai tab đều có dữ liệu cho mọi mã." if bad == 0 else f"{bad} mã có tab rỗng hoặc lỗi.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
