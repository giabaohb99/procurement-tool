"""So lược đồ DB đang nối (settings.db_url) với model bằng alembic compare_metadata, có so kiểu cột (bao-CR-820).

Mỗi khác biệt được chuẩn hóa thành MỘT dòng chữ ổn định (không có địa chỉ bộ nhớ) để so với tệp nền.

    python scripts/so_luoc_do_voi_model.py                       # in mọi khác biệt, exit 0
    python scripts/so_luoc_do_voi_model.py --nen scripts/chuoi_migration_lech_nen.txt
        # exit 1 nếu có khác biệt MỚI ngoài nền; khác biệt nền đã hết thì chỉ báo
    python scripts/so_luoc_do_voi_model.py --ghi-nen <tệp>       # ghi tệp nền (chỉ dùng khi dọn bớt lệch)

Tệp nền ghi các lệch CÓ SẴN giữa chuỗi migration và model (migration viết tay để cột nullable, chỉ mục khác tên...).
Đọc thêm: doc/tai-lieu-ky-thuat/van-hanh/kiem-chuoi-migration-tu-db-trong.md
"""
import argparse
import sys
import warnings

from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from sqlalchemy import create_engine

import app.core.all_models  # noqa: F401  (đăng ký toàn bộ bảng vào Base.metadata)
from app.core.base_model import Base
from app.core.config import settings


def format_value(value) -> str:
    """Giá trị cũ / mới của một khác biệt cột, bỏ phần địa chỉ bộ nhớ của DefaultClause."""
    arg = getattr(value, "arg", value)
    text = getattr(arg, "text", None)
    return text if text is not None else repr(arg)


def format_columns(obj) -> str:
    return ",".join(c.name for c in obj.columns)


def format_diff(diff) -> list[str]:
    """Chuyển một mục kết quả của compare_metadata thành các dòng chữ ổn định."""
    if isinstance(diff, list):
        lines = []
        for op, _schema, table, column, _existing, old, new in diff:
            lines.append(f"{op} {table}.{column} {format_value(old)} -> {format_value(new)}")
        return lines
    op = diff[0]
    if op in ("add_table", "remove_table"):
        return [f"{op} {diff[1].name}"]
    if op in ("add_column", "remove_column"):
        return [f"{op} {diff[2]}.{diff[3].name}"]
    if op in ("add_index", "remove_index"):
        index = diff[1]
        return [f"{op} {index.table.name} {index.name} ({format_columns(index)}) unique={bool(index.unique)}"]
    if op in ("add_constraint", "remove_constraint"):
        constraint = diff[1]
        return [f"{op} {constraint.table.name} {constraint.name} ({format_columns(constraint)})"]
    if op in ("add_fk", "remove_fk"):
        fk = diff[1]
        return [f"{op} {fk.parent.name} {fk.name} ({format_columns(fk)}) -> {fk.referred_table.name}"]
    return [f"{op} {diff!r}"]


def collect_diffs() -> list[str]:
    engine = create_engine(settings.db_url)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # cảnh báo cột tính toán (Computed) không so được
        with engine.connect() as conn:
            context = MigrationContext.configure(conn, opts={"compare_type": True})
            raw = compare_metadata(context, Base.metadata)
    lines = []
    for diff in raw:
        lines.extend(format_diff(diff))
    return sorted(set(lines))


def read_baseline(path: str) -> set[str]:
    with open(path, encoding="utf-8") as f:
        return {line.rstrip("\n") for line in f if line.strip() and not line.startswith("#")}


def main() -> int:
    parser = argparse.ArgumentParser(description="So lược đồ DB với model (compare_metadata).")
    parser.add_argument("--nen", help="tệp nền: exit 1 nếu có khác biệt ngoài tệp này")
    parser.add_argument("--ghi-nen", help="ghi danh sách khác biệt hiện tại thành tệp nền")
    args = parser.parse_args()

    current = collect_diffs()
    if args.ghi_nen:
        with open(args.ghi_nen, "w", encoding="utf-8", newline="\n") as f:
            f.write("# Lệch có sẵn giữa chuỗi migration (dựng từ DB trống) và model. Sinh bằng\n")
            f.write("# scripts/so_luoc_do_voi_model.py --ghi-nen; chỉ được BỚT dòng khi dọn lệch (bao-CR-820).\n")
            for line in current:
                f.write(line + "\n")
        print(f"Đã ghi {len(current)} dòng nền vào {args.ghi_nen}")
        return 0

    if not args.nen:
        for line in current:
            print(line)
        print(f"Tổng khác biệt: {len(current)}")
        return 0

    baseline = read_baseline(args.nen)
    new = [line for line in current if line not in baseline]
    gone = sorted(baseline - set(current))
    print(f"Khác biệt hiện tại: {len(current)} · nền: {len(baseline)} · mới: {len(new)} · nền đã hết: {len(gone)}")
    for line in gone:
        print(f"  [nền đã hết, nên bớt khỏi tệp nền] {line}")
    for line in new:
        print(f"  [MỚI] {line}")
    if new:
        print("KHÔNG ĐẠT: lược đồ dựng từ chuỗi migration lệch model ở chỗ mới (xem các dòng [MỚI]).")
        return 1
    print("ĐẠT: không có khác biệt mới ngoài nền.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
