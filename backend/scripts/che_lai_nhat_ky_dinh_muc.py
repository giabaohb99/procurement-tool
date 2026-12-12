"""Che lại giá trị định mức đã lưu trong `tab_change_log` — dùng khi LÙI duoc-CR-816 (plan phase-01 mục 3.4).

P6 bỏ che lúc ghi cho `tab_bom`, `tab_bom_line` (che lúc đọc theo `bom.read`). Lùi (revert) thì người có `change_log.read` sẽ đọc
thẳng giá trị đã lưu: chạy script này TRƯỚC khi revert để che lại mọi dòng từ ngày deploy.

    docker compose exec -T api python -m scripts.che_lai_nhat_ky_dinh_muc --from 2026-12-20            # chỉ đếm
    docker compose exec -T api python -m scripts.che_lai_nhat_ky_dinh_muc --from 2026-12-20 --apply    # ghi

`op = 2` cột gác -> `before_value = after_value = NULL`, `is_masked = 1`; `op = 1, 3` -> khóa gác trong `snapshot_json` thành `"***"`
(đọc, sửa, ghi bằng Python, không `JSON_SET`, để chạy cả SQLite trong bài kiểm). Theo lô 2.000 dòng theo `id`; chạy lại được (dòng đã
che bỏ qua). Không động gói lưu trữ tháng đã đẩy đi. Đi qua SQLAlchemy, không `mysql -e`.
"""
import argparse
import sys
from datetime import datetime

from sqlalchemy import select

from app.core.change_log_read_policy import MASK_TOKEN, READ_GATED_COLUMNS
from app.modules.change_log.model import ChangeLog

BATCH = 2000
TABLES = ("tab_bom", "tab_bom_line")


def _needs_mask(row: ChangeLog) -> bool:
    columns = READ_GATED_COLUMNS[row.table_name][1]
    if row.op == 2:
        return row.field in columns and not (row.before_value is None and row.after_value is None and row.is_masked)
    snap = row.snapshot_json
    return isinstance(snap, dict) and any(c in snap and snap[c] != MASK_TOKEN for c in columns)


def mask_rows(db, from_date: datetime, apply: bool) -> dict:
    """Che (hoặc chỉ đếm) các dòng từ `from_date`. Trả `{(bảng, op): số dòng cần che}`; `apply` thì commit từng lô."""
    counts: dict[tuple[str, int], int] = {}
    last_id = 0
    while True:
        rows = db.scalars(
            select(ChangeLog).where(ChangeLog.id > last_id, ChangeLog.table_name.in_(TABLES),
                                    ChangeLog.created_at >= from_date).order_by(ChangeLog.id).limit(BATCH)).all()
        if not rows:
            break
        last_id = rows[-1].id
        for row in rows:
            if not _needs_mask(row):
                continue
            key = (row.table_name, row.op)
            counts[key] = counts.get(key, 0) + 1
            if not apply:
                continue
            columns = READ_GATED_COLUMNS[row.table_name][1]
            if row.op == 2:
                row.before_value = None
                row.after_value = None
            else:
                row.snapshot_json = {k: (MASK_TOKEN if k in columns else v) for k, v in row.snapshot_json.items()}
            row.is_masked = True
        if apply:
            db.commit()
        else:
            db.expire_all()
    return counts


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--from", dest="from_date", required=True, help="YYYY-MM-DD, ngày deploy P6")
    ap.add_argument("--apply", action="store_true", help="ghi thật (mặc định chỉ đếm)")
    args = ap.parse_args(argv)
    try:
        start = datetime.strptime(args.from_date, "%Y-%m-%d")
    except ValueError:
        print("--from phải là YYYY-MM-DD", file=sys.stderr)
        return 2
    import app.core.all_models  # noqa: F401
    from app.core.database import SessionLocal

    with SessionLocal() as db:
        counts = mask_rows(db, start, args.apply)
    total = sum(counts.values())
    for (table, op), n in sorted(counts.items()):
        print(f"{table} op={op}: {n}")
    print(("Đã che " if args.apply else "Sẽ che (chưa ghi) ") + f"{total} dòng")
    return 0


if __name__ == "__main__":
    sys.exit(main())
