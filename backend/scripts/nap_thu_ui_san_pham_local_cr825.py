"""Nạp THỬ GIAO DIỆN phần Sản phẩm trên DB LOCAL (duoc-CR-825): đủ dữ liệu để bấm thử mọi màn đã làm. KHÔNG phải dữ liệu thật.

    # xem trước (chỉ đọc)
    docker compose exec -T api python -m scripts.nap_thu_ui_san_pham_local_cr825 --dry-run
    # ghi: cần đủ ba cờ chặn đích (lần đầu bị từ chối thì câu từ chối in mã máy để gõ lại ở --xac-nhan-may) + sao lưu tự động
    docker compose exec -T -e P7_LOCAL_DB_HOSTNAME=<@@hostname của db> api python -m scripts.nap_thu_ui_san_pham_local_cr825 \\
        --cho-ghi-local --xac-nhan-db procurement --xac-nhan-may <@@server_uuid> --thu-muc-sao-luu /tmp/p8-sao-luu [--da-sao-luu <tệp>]
    # thêm một trong: --xoa-lo (dọn đúng lô này) | --p8-chuan-bi (MAU3123 + 4 mã + định mức 5 mã) | --hoan-nguyen-p8 | --bat-cong-tac | --tat-cong-tac

Mọi ghi đi qua API thật (xem `..._chung.py`); chạy lại không đẻ trùng. Mã mang nhãn `THUUI-`, mô tả mang `[THU UI]`; không đụng `THU825_*`, `ZZ-*`.
"""
import argparse
import sys

from scripts.nap_thu_dinh_muc_bao_bi_local_cr825 import _guard_and_backup, apply_plan, build_plan

from .nap_thu_ui_san_pham_local_cr825_chung import Ctx
from .nap_thu_ui_san_pham_local_cr825_dinh_muc import run_boms
from .nap_thu_ui_san_pham_local_cr825_gia_nvl_phien_xem import run_price_cases, run_view_sessions
from .nap_thu_ui_san_pham_local_cr825_ma_ncc import run_pairs
from .nap_thu_ui_san_pham_local_cr825_p8 import drop_incomplete_boms, revert_p8, run_p8_prepare, switch, uncovered
from .nap_thu_ui_san_pham_local_cr825_phap_ly import run_legal, run_legal_manual, run_processor_demo
from .nap_thu_ui_san_pham_local_cr825_san_pham import run_history, run_products
from .nap_thu_ui_san_pham_local_cr825_tai_khoan import run_accounts
from .nap_thu_ui_san_pham_local_cr825_xoa_lo import delete_batch


def parse(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--dry-run", action="store_true", help="chỉ in việc sẽ làm, không ghi")
    for flag in ("xoa-lo", "p8-chuan-bi", "hoan-nguyen-p8", "bat-cong-tac", "tat-cong-tac"):
        ap.add_argument("--" + flag, action="store_true")
    ap.add_argument("--cho-ghi-local", action="store_true")
    ap.add_argument("--xac-nhan-db", default="")
    ap.add_argument("--xac-nhan-may", default="")
    ap.add_argument("--thu-muc-sao-luu", default="/tmp/p8-sao-luu")
    ap.add_argument("--da-sao-luu", default=None)
    return ap.parse_args(argv)


def load_all(ctx: Ctx) -> None:
    """Dựng cả lô theo thứ tự phụ thuộc: mã -> định mức -> Giá NVL -> mã nhà cung cấp -> pháp lý -> phiên xem -> lịch sử."""
    run_products(ctx)
    run_boms(ctx)
    run_price_cases(ctx)
    run_pairs(ctx)
    run_legal(ctx)
    run_legal_manual(ctx)
    run_processor_demo(ctx)
    run_history(ctx)
    run_view_sessions(ctx)
    run_accounts(ctx)


def main(argv: list[str] | None = None) -> int:
    args = parse(argv)
    from app.core.database import SessionLocal
    from app.modules.production_data_loader.source_rows import SourceError

    if args.dry_run:
        with SessionLocal() as db:
            load_all(Ctx(db, dry=True))
        return 0
    try:
        user_id = _guard_and_backup(args)
    except SourceError as exc:
        print(exc)
        return 2
    with SessionLocal() as db:
        ctx = Ctx(db)
        if args.xoa_lo:
            delete_batch(ctx)
        elif args.hoan_nguyen_p8:
            revert_p8(ctx)
        elif args.p8_chuan_bi:
            run_p8_prepare(ctx)
            ctx.say(f"Bỏ {drop_incomplete_boms(ctx)} bản nạp thử thiếu dòng để nạp lại.")
            plan = build_plan(db)
            ctx.say(f"Nạp định mức cho {len(plan.boms)} mã (bỏ {len(plan.skipped)}): {apply_plan(db, plan, user_id)} bản.")
            ctx.say(f"Mã chưa phủ sau khi nạp: {uncovered(ctx)}")
        elif args.bat_cong_tac or args.tat_cong_tac:
            ctx.say("Công tắc: " + str(switch(ctx, on=args.bat_cong_tac)))
        else:
            load_all(ctx)
    return 0


if __name__ == "__main__":
    sys.exit(main())
