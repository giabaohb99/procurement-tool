"""Nạp ảnh chụp dữ liệu quản lý máy chủ của webvpn (dego-ketoan) vào bản gương VPN của ERP (duoc-CR-805).

Ảnh chụp là tệp JSON `{"exported_at", "tables": {...}}` xuất CHỈ ĐỌC từ DB webvpn (cách xuất ghi ở
doc/erp/ke-toan/plans/261205-vo-phan-he-ke-toan-duoc-cr-805/phase-05-dong-bo-dego-ketoan.md, mục Nạp dữ liệu đầu).
Tệp có email / số điện thoại: để ngoài repo, xóa sau khi nạp.

    python -m scripts.nap_vpn_tu_webvpn /tmp/snapshot.json --dry-run   # chạy thử, lùi lại hết
    python -m scripts.nap_vpn_tu_webvpn /tmp/snapshot.json             # nạp thật, ghi một dòng lượt chạy vào sổ đồng bộ
"""
import argparse
import json
import sys

import app.core.all_models  # noqa: F401  nạp đủ model trước khi mở phiên
from app.core.database import SessionLocal
from app.modules.vpn.snapshot_loader import load_snapshot


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("snapshot", help="đường tệp JSON ảnh chụp")
    parser.add_argument("--dry-run", action="store_true", help="chạy thử, không ghi gì")
    args = parser.parse_args()
    with open(args.snapshot, encoding="utf-8") as fh:
        snapshot = json.load(fh)
    db = SessionLocal()
    try:
        summary = load_snapshot(db, snapshot, dry_run=args.dry_run)
    finally:
        db.close()
    print(("CHẠY THỬ (đã lùi lại) — " if args.dry_run else "ĐÃ NẠP — ") + f"ảnh chụp lúc {summary['exported_at']}")
    for entity, counts in summary["stats"].items():
        print(f"  {entity:18} {counts}")
    for line in summary["errors"]:
        print(f"  LỖI {line}")
    if summary.get("sync_log_id"):
        print(f"  dòng sổ đồng bộ #{summary['sync_log_id']}")
    return 1 if summary["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
