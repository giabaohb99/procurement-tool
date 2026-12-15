"""Dòng lệnh P7a: `python -m app.modules.production_data_loader --nhan-mac ... --phap-ly ... --anh-xa ... --bao-cao <thư mục> --che-do thu|ghi`.

`thu` (mặc định): phiên MySQL READ ONLY, chỉ ghi báo cáo ra thư mục NGOÀI repo. `ghi`: kiểm đích trên kết nối thật (target_guard) rồi ghi qua
service; đích `procurement` của compose local cần `--cho-ghi-local --xac-nhan-db procurement`. `--xoa-lo <id>` xóa bản ghi còn nguyên do lô tạo.
Màn hình chỉ in SỐ ĐẾM.
"""
import argparse
import sys

from .source_rows import SourceError
from .summary_builder import render_markdown


def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="production_data_loader", description="Nạp dữ liệu phần Sản phẩm (P7a)")
    p.add_argument("--nhan-mac", help="tệp .xlsx Quản lý nhãn mác")
    p.add_argument("--phap-ly", help="tệp .xlsx Pháp lý sản phẩm")
    p.add_argument("--anh-xa", help="tệp JSON ánh xạ giá trị (ngoài repo)")
    p.add_argument("--bao-cao", help="thư mục ghi báo cáo, PHẢI nằm ngoài repo")
    p.add_argument("--che-do", default="thu", choices=["thu", "ghi"], help="`thu` (chạy thử, READ ONLY) hoặc `ghi`")
    p.add_argument("--sheet", action="append", default=[], metavar="VAI=TÊN", help="chỉ rõ sheet cho một vai khi có nhiều sheet cùng chữ ký")
    p.add_argument("--cho-ghi-local", action="store_true", help="cho phép ghi vào database procurement của compose local")
    p.add_argument("--xac-nhan-db", default="", help="tên database xác nhận (đường ghi local)")
    p.add_argument("--xac-nhan-may", default="", help="mã máy chủ MySQL (@@server_uuid) mà lần bị từ chối đã in ra; bắt buộc ở đường ghi local")
    p.add_argument("--da-sao-luu", default=None, help="tệp mysqldump mới (trong container) thay cho bước tự sao lưu của đường ghi local")
    p.add_argument("--xac-nhan-xoa-lo", type=int, default=0, help="gõ lại số lô khi dùng --xoa-lo")
    p.add_argument("--chap-nhan-nhat-ky-lon", action="store_true", help="cho phép vượt trần 60.000 dòng nhật ký hành động")
    p.add_argument("--nghi-ms", type=int, default=0, help="nghỉ giữa hai việc (mili giây)")
    p.add_argument("--xoa-lo", type=int, default=0, help="xóa bản ghi còn nguyên do lô này tạo")
    return p.parse_args(argv)


def _choices(items: list[str]) -> dict[str, str]:
    choice: dict[str, str] = {}
    for item in items:
        role, sep, name = item.partition("=")
        if not sep or not role or not name:
            raise SourceError("--sheet phải có dạng VAI=TÊN")
        choice[role] = name
    return choice


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    try:
        if args.xoa_lo:
            from app.core.database import SessionLocal
            from .delete_run import run_delete
            done = run_delete(SessionLocal, args.xoa_lo, allow_local=args.cho_ghi_local, confirm_db=args.xac_nhan_db,
                              confirm_machine=args.xac_nhan_may, confirm_delete=args.xac_nhan_xoa_lo)
            for key, n in sorted(done.items()):
                print(f"{key}: {n}")
            return 0
        if not args.bao_cao or not (args.nhan_mac or args.phap_ly):
            print("DỪNG: cần --bao-cao và ít nhất một trong --nhan-mac, --phap-ly")
            return 2
        paths, choice = {"nhan_mac": args.nhan_mac, "phap_ly": args.phap_ly}, _choices(args.sheet)
        if args.che_do == "ghi":
            from .run_batch import apply_run
            out = apply_run(paths, args.anh_xa, args.bao_cao, choice, allow_local=args.cho_ghi_local, confirm_db=args.xac_nhan_db, confirm_machine=args.xac_nhan_may, backup_file=args.da_sao_luu,
                            accept_big_log=args.chap_nhan_nhat_ky_lon, nap_ms=args.nghi_ms)
        else:
            from .dry_run import run
            out = run(paths, args.anh_xa, args.bao_cao, choice)
    except SourceError as exc:
        print(f"DỪNG: {exc}")
        return 2
    print(render_markdown(out["sections"]))
    print(f"Báo cáo lệch: {out['xlsx']}\nTóm tắt: {out['md']}\nTổng thời gian: {out['elapsed']} giây")
    return 0 if out.get("ok", True) else 1


if __name__ == "__main__":
    sys.exit(main())
